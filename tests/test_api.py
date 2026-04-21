from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from api import app


client = TestClient(app)
ARTIFACTS_AVAILABLE = Path("models/model.pkl").exists() and Path("models/scaler.pkl").exists()


def make_payload():
    values = {f"V{i}": float(np.random.randn()) for i in range(1, 29)}
    values["Time"] = float(np.random.uniform(0, 172800))
    values["Amount"] = float(np.random.uniform(0.01, 5000))
    return {"values": values}


def test_prediction_output_is_valid():
    if not ARTIFACTS_AVAILABLE:
        pytest.skip("Model artifacts are not committed; train locally to run prediction tests.")

    response = client.post("/predict", json=make_payload())
    assert response.status_code == 200
    body = response.json()
    assert 0.0 <= body["fraud_probability"] <= 1.0
    assert isinstance(body["is_fraud"], bool)
    assert isinstance(body["threshold"], float)
    assert len(body["top_reasons"]) == 5


def test_homepage_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Morocco Card Fraud Guard" in response.text


def test_prediction_reason_shape():
    if not ARTIFACTS_AVAILABLE:
        pytest.skip("Model artifacts are not committed; train locally to run prediction tests.")

    response = client.post("/predict", json=make_payload())
    assert response.status_code == 200
    reason = response.json()["top_reasons"][0]
    assert {"feature", "raw_value", "scaled_value", "importance", "contribution"} <= set(reason.keys())


def test_missing_feature_rejected():
    payload = make_payload()
    payload["values"].pop("V1")
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def make_transaction_payload():
    return {
        "card_number": "4111111111111111",
        "expiry_month": 12,
        "expiry_year": 2030,
        "cvv": "123",
        "amount": 80.0,
        "currency": "USD",
        "billing_country": "US",
        "ip_country": "US",
        "card_country": "US",
        "is_3ds_authenticated": True,
        "attempts_last_24h": 0,
        "chargebacks_last_90d": 0,
        "email_age_days": 365,
        "hour_local": 14,
        "is_weekend": False,
        "is_new_device": False,
        "device_changes_last_7d": 0,
        "ip_risk_score": 10,
        "amount_7d_avg": 120.0,
        "amount_7d_std": 40.0,
        "merchant_category": "grocery",
        "profile": "global",
    }


def test_assess_transaction_approve():
    payload = make_transaction_payload()
    response = client.post("/assess-transaction", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "approve"
    assert body["risk_score"] < 35
    assert body["risk_band"] == "low"
    assert body["card_valid"] is True
    assert len(body["recommended_actions"]) >= 1


def test_assess_transaction_manual_review():
    payload = make_transaction_payload()
    payload["amount"] = 1700
    payload["is_3ds_authenticated"] = False
    response = client.post("/assess-transaction", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "manual_review"
    assert 35 <= body["risk_score"] < 70
    assert body["risk_band"] == "medium"


def test_assess_transaction_block():
    payload = make_transaction_payload()
    payload["card_number"] = "1234567890123456"
    payload["expiry_year"] = 2020
    payload["cvv"] = "12a"
    payload["amount"] = 6500
    payload["billing_country"] = "US"
    payload["ip_country"] = "NG"
    payload["card_country"] = "US"
    payload["is_3ds_authenticated"] = False
    payload["attempts_last_24h"] = 9
    payload["chargebacks_last_90d"] = 2
    payload["email_age_days"] = 2

    response = client.post("/assess-transaction", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "block"
    assert body["risk_score"] >= 70
    assert body["risk_band"] == "high"
    assert body["card_valid"] is False


def test_assess_transaction_ma_profile_tolerates_common_cross_border():
    payload = {
        "card_number": "4111111111111111",
        "expiry_month": 12,
        "expiry_year": 2030,
        "cvv": "123",
        "amount": 900.0,
        "currency": "MAD",
        "billing_country": "MA",
        "ip_country": "FR",
        "card_country": "MA",
        "is_3ds_authenticated": True,
        "attempts_last_24h": 1,
        "chargebacks_last_90d": 0,
        "email_age_days": 400,
        "hour_local": 14,
        "is_weekend": False,
        "is_new_device": False,
        "device_changes_last_7d": 0,
        "ip_risk_score": 10,
        "amount_7d_avg": 800.0,
        "amount_7d_std": 120.0,
        "merchant_category": "grocery",
        "profile": "ma",
    }
    response = client.post("/assess-transaction", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["decision"] == "approve"
    assert body["risk_score"] < 30


def test_assess_transaction_high_ip_and_new_device_escalates():
    payload = make_transaction_payload()
    payload["profile"] = "ma"
    payload["ip_country"] = "RU"
    payload["billing_country"] = "MA"
    payload["card_country"] = "MA"
    payload["is_new_device"] = True
    payload["device_changes_last_7d"] = 4
    payload["ip_risk_score"] = 88
    payload["is_3ds_authenticated"] = False
    payload["merchant_category"] = "digital_goods"

    response = client.post("/assess-transaction", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["risk_score"] >= 30
    assert body["decision"] in {"manual_review", "block"}
