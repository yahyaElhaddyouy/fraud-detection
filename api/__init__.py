from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.preprocess import engineer_features

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "web"
MODEL_PATH = Path("models/model.pkl")
SCALER_PATH = Path("models/scaler.pkl")
THRESHOLD_PATH = Path("models/threshold.json")

RAW_FEATURES = [f"V{i}" for i in range(1, 29)] + ["Time", "Amount"]
MODEL_FEATURES = [f"V{i}" for i in range(1, 29)] + ["Amount_log", "Hour"]

app = FastAPI(title="Fraud Detection API", version="1.0.0")
if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


class PredictionRequest(BaseModel):
    values: Dict[str, float] = Field(
        ...,
        description="Raw transaction values: V1..V28, Time, Amount",
    )


class Reason(BaseModel):
    feature: str
    raw_value: float
    scaled_value: float
    importance: float
    contribution: float


class PredictionResponse(BaseModel):
    fraud_probability: float
    threshold: float
    is_fraud: bool
    top_reasons: List[Reason]


class RiskReason(BaseModel):
    code: str
    points: int
    message: str


class TransactionAssessmentRequest(BaseModel):
    card_number: str = Field(..., min_length=12, max_length=19)
    expiry_month: int = Field(..., ge=1, le=12)
    expiry_year: int = Field(..., ge=2000, le=2100)
    cvv: str = Field(..., min_length=3, max_length=4)
    amount: float = Field(..., ge=0)
    currency: str = Field(default="MAD", min_length=3, max_length=10)
    billing_country: str = Field(default="MA", min_length=2, max_length=32)
    ip_country: str = Field(default="MA", min_length=2, max_length=32)
    card_country: str = Field(default="MA", min_length=2, max_length=32)
    is_3ds_authenticated: bool = False
    attempts_last_24h: int = Field(default=0, ge=0)
    chargebacks_last_90d: int = Field(default=0, ge=0)
    email_age_days: int = Field(default=365, ge=0)
    hour_local: int = Field(default=14, ge=0, le=23)
    is_weekend: bool = False
    is_new_device: bool = False
    device_changes_last_7d: int = Field(default=0, ge=0)
    ip_risk_score: int = Field(default=10, ge=0, le=100)
    amount_7d_avg: float = Field(default=0, ge=0)
    amount_7d_std: float = Field(default=1, gt=0)
    merchant_category: Literal[
        "grocery",
        "utilities",
        "travel",
        "digital_goods",
        "cash_withdrawal",
        "gambling",
        "electronics",
        "other",
    ] = "other"
    profile: Literal["ma", "global"] = "ma"


class TransactionAssessmentResponse(BaseModel):
    risk_score: int
    risk_band: Literal["low", "medium", "high"]
    decision: Literal["approve", "manual_review", "block"]
    card_valid: bool
    reasons: List[RiskReason]
    recommended_actions: List[str]


def _load_threshold() -> float:
    if not THRESHOLD_PATH.exists():
        return 0.5

    with THRESHOLD_PATH.open("r", encoding="utf-8") as threshold_file:
        payload = json.load(threshold_file)
    return float(payload.get("threshold", 0.5))


def _luhn_check(card_number: str) -> bool:
    digits = [int(ch) for ch in card_number if ch.isdigit()]
    if len(digits) < 12:
        return False

    total = 0
    parity = len(digits) % 2
    for index, digit in enumerate(digits):
        value = digit
        if index % 2 == parity:
            value *= 2
            if value > 9:
                value -= 9
        total += value
    return total % 10 == 0


def _is_expired(expiry_month: int, expiry_year: int) -> bool:
    now = datetime.now(timezone.utc)
    return (expiry_year, expiry_month) < (now.year, now.month)


def _add_reason(reasons: List[RiskReason], code: str, points: int, message: str) -> None:
    reasons.append(RiskReason(code=code, points=points, message=message))


COUNTRY_ALIASES = {
    "MAR": "MA",
    "MOROCCO": "MA",
    "UNITED STATES": "US",
    "USA": "US",
    "FRANCE": "FR",
    "SPAIN": "ES",
}

TRUSTED_CROSS_BORDER_FOR_MA = {"MA", "FR", "ES", "BE", "NL", "IT", "DE", "GB", "AE", "SA", "US", "CA"}
MA_SUPPORTED_CURRENCIES = {"MAD", "EUR", "USD"}


def _normalize_country(value: str) -> str:
    raw = value.strip().upper()
    if raw in COUNTRY_ALIASES:
        return COUNTRY_ALIASES[raw]
    if len(raw) == 2:
        return raw
    if len(raw) == 3 and raw not in {"MAD", "USD", "EUR"}:
        return COUNTRY_ALIASES.get(raw, raw[:2])
    return COUNTRY_ALIASES.get(raw, raw[:2])


def _normalize_currency(value: str) -> str:
    return value.strip().upper()


def _load_artifacts():
    if not MODEL_PATH.exists() or not SCALER_PATH.exists():
        raise FileNotFoundError("Model artifacts missing. Train the model first.")
    model = joblib.load(MODEL_PATH)
    scaler = joblib.load(SCALER_PATH)
    threshold = _load_threshold()
    return model, scaler, threshold


def _prepare_features(values: Dict[str, float]) -> pd.DataFrame:
    missing = [feature for feature in RAW_FEATURES if feature not in values]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

    raw_df = pd.DataFrame([{feature: values[feature] for feature in RAW_FEATURES}])
    engineered = engineer_features(raw_df)
    return engineered[MODEL_FEATURES]


def _top_reasons(
    raw_input: Dict[str, float],
    transformed_row: pd.Series,
    scaled_vector: np.ndarray,
    importances: np.ndarray,
    top_k: int = 5,
) -> List[Reason]:
    contributions = np.abs(scaled_vector * importances)
    top_idx = np.argsort(contributions)[::-1][:top_k]
    reasons: List[Reason] = []
    for index in top_idx:
        feature = MODEL_FEATURES[index]
        raw_value = transformed_row[feature] if feature in transformed_row else raw_input.get(feature, 0.0)
        reasons.append(
            Reason(
                feature=feature,
                raw_value=float(raw_value),
                scaled_value=float(scaled_vector[index]),
                importance=float(importances[index]),
                contribution=float(contributions[index]),
            )
        )
    return reasons


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def home() -> FileResponse:
    index_file = WEB_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Web UI not found.")
    return FileResponse(index_file)


@app.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest) -> PredictionResponse:
    try:
        feature_frame = _prepare_features(payload.values)
        model, scaler, threshold = _load_artifacts()
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    scaled = scaler.transform(feature_frame)
    probability = float(model.predict_proba(scaled)[0][1])
    importances = getattr(model, "feature_importances_", np.ones(len(MODEL_FEATURES), dtype=float))
    reasons = _top_reasons(
        raw_input=payload.values,
        transformed_row=feature_frame.iloc[0],
        scaled_vector=scaled[0],
        importances=np.asarray(importances, dtype=float),
    )
    return PredictionResponse(
        fraud_probability=probability,
        threshold=threshold,
        is_fraud=probability >= threshold,
        top_reasons=reasons,
    )


@app.post("/assess-transaction", response_model=TransactionAssessmentResponse)
def assess_transaction(payload: TransactionAssessmentRequest) -> TransactionAssessmentResponse:
    reasons: List[RiskReason] = []
    risk_score = 0

    card_number = "".join(ch for ch in payload.card_number if ch.isdigit())
    currency = _normalize_currency(payload.currency)
    card_country = _normalize_country(payload.card_country)
    billing_country = _normalize_country(payload.billing_country)
    ip_country = _normalize_country(payload.ip_country)

    card_valid = _luhn_check(card_number)
    if not card_valid:
        _add_reason(reasons, "card_number_invalid", 100, "Card number failed Luhn validity check.")
        risk_score += 100

    if _is_expired(payload.expiry_month, payload.expiry_year):
        _add_reason(reasons, "card_expired", 100, "Card expiry date is in the past.")
        risk_score += 100

    if len(payload.cvv) not in (3, 4) or not payload.cvv.isdigit():
        _add_reason(reasons, "cvv_invalid", 40, "CVV format is invalid.")
        risk_score += 40

    if payload.profile == "ma":
        if payload.amount >= 8000:
            _add_reason(reasons, "high_amount_ma", 15, "Amount is high for a MAD transaction profile.")
            risk_score += 15
        if payload.amount >= 20000:
            _add_reason(reasons, "very_high_amount_ma", 25, "Amount is very high for a MAD transaction profile.")
            risk_score += 25
        if card_country == "MA" and currency not in MA_SUPPORTED_CURRENCIES:
            _add_reason(reasons, "currency_mismatch_ma", 12, "Currency is unusual for a Moroccan card profile.")
            risk_score += 12
    else:
        if payload.amount >= 1500:
            _add_reason(reasons, "high_amount", 25, "Transaction amount is unusually high.")
            risk_score += 25
        if payload.amount >= 5000:
            _add_reason(reasons, "very_high_amount", 35, "Transaction amount is very high.")
            risk_score += 35

    if billing_country != ip_country:
        _add_reason(reasons, "billing_ip_mismatch", 12, "Billing country does not match IP country.")
        risk_score += 12

    if card_country != ip_country:
        if payload.profile == "ma" and card_country == "MA" and ip_country in TRUSTED_CROSS_BORDER_FOR_MA:
            _add_reason(
                reasons,
                "card_ip_cross_border_trusted",
                8,
                "IP is cross-border but in a common trusted region for Moroccan traffic.",
            )
            risk_score += 8
        else:
            _add_reason(reasons, "card_ip_mismatch", 22, "Card issuer country does not match IP country.")
            risk_score += 22

    if not payload.is_3ds_authenticated:
        _add_reason(reasons, "no_3ds", 15, "3DS authentication was not completed.")
        risk_score += 15

    if payload.attempts_last_24h >= 10:
        _add_reason(reasons, "velocity_risk_high", 25, "Very high number of payment attempts in the last 24 hours.")
        risk_score += 25
    elif payload.attempts_last_24h >= 5:
        _add_reason(reasons, "velocity_risk", 15, "Elevated payment attempts in the last 24 hours.")
        risk_score += 15

    if payload.chargebacks_last_90d >= 1:
        _add_reason(reasons, "chargeback_history", 25, "Recent chargeback history increases fraud risk.")
        risk_score += 25

    # Behavior and contextual signals.
    if payload.is_new_device:
        _add_reason(reasons, "new_device", 12, "Transaction comes from a new device.")
        risk_score += 12

    if payload.device_changes_last_7d >= 3:
        _add_reason(reasons, "frequent_device_change", 14, "Multiple device changes in the last 7 days.")
        risk_score += 14

    if payload.ip_risk_score >= 80:
        _add_reason(reasons, "high_ip_risk", 25, "IP intelligence indicates high fraud risk.")
        risk_score += 25
    elif payload.ip_risk_score >= 60:
        _add_reason(reasons, "medium_ip_risk", 12, "IP intelligence indicates moderate fraud risk.")
        risk_score += 12

    if payload.amount_7d_avg > 0:
        anomaly_ratio = (payload.amount - payload.amount_7d_avg) / max(payload.amount_7d_std, 1.0)
        if anomaly_ratio >= 4:
            _add_reason(reasons, "amount_spike", 20, "Amount is much higher than recent customer behavior.")
            risk_score += 20
        elif anomaly_ratio >= 2.5:
            _add_reason(reasons, "amount_above_pattern", 10, "Amount is above normal customer behavior.")
            risk_score += 10

    if payload.profile == "ma":
        if payload.hour_local <= 5 and payload.amount >= 3000:
            _add_reason(reasons, "late_night_high_amount_ma", 10, "Late-night high amount is unusual for MA profile.")
            risk_score += 10
        if payload.merchant_category in {"cash_withdrawal", "gambling"} and payload.amount >= 2000:
            _add_reason(reasons, "high_risk_mcc_ma", 15, "High-risk merchant category with large amount.")
            risk_score += 15
    else:
        if payload.merchant_category in {"cash_withdrawal", "gambling"}:
            _add_reason(reasons, "high_risk_mcc", 12, "Merchant category is commonly associated with fraud.")
            risk_score += 12

    if payload.email_age_days < 3:
        _add_reason(reasons, "new_email", 20, "Very new email profile.")
        risk_score += 20
    elif payload.email_age_days < 30:
        _add_reason(reasons, "young_email", 8, "Relatively new email profile.")
        risk_score += 8

    risk_score = min(risk_score, 100)
    if risk_score >= 65:
        risk_band: Literal["low", "medium", "high"] = "high"
        decision: Literal["approve", "manual_review", "block"] = "block"
    elif risk_score >= 30:
        risk_band = "medium"
        decision = "manual_review"
    else:
        risk_band = "low"
        decision = "approve"

    if not reasons:
        _add_reason(reasons, "low_risk", 0, "No major fraud indicators were detected.")

    recommended_actions: List[str] = []
    if decision == "approve":
        recommended_actions.append("Approve transaction and continue passive monitoring.")
    elif decision == "manual_review":
        recommended_actions.append("Trigger step-up verification (OTP/3DS challenge).")
        recommended_actions.append("Queue transaction for analyst review.")
    else:
        recommended_actions.append("Block transaction immediately.")
        recommended_actions.append("Require customer support verification before next attempt.")
        recommended_actions.append("Add session/IP to temporary watchlist.")

    return TransactionAssessmentResponse(
        risk_score=risk_score,
        risk_band=risk_band,
        decision=decision,
        card_valid=card_valid,
        reasons=reasons,
        recommended_actions=recommended_actions,
    )
