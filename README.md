# Fraud Detection

End-to-end fraud detection project with feature engineering, XGBoost training, threshold tuning, FastAPI inference, Moroccan transaction risk assessment, and a modern responsive web interface.

## Project Structure

- `src/preprocess.py`: Data loading, feature engineering, split, SMOTE, scaling.
- `src/train.py`: Model training with MLflow logging and calibrated threshold export.
- `src/evaluate.py`: Reusable evaluation and threshold-selection utilities.
- `src/tune_threshold.py`: CLI script to retune threshold on evaluation data.
- `src/trust_check.py`: Production trust checks (out-of-time validation + business-cost thresholding).
- `api/__init__.py`: FastAPI app with web UI (`/`), `/health`, ML `/predict`, and production-style `/assess-transaction`.
- `web/`: Frontend assets (`index.html`, `styles.css`, `app.js`).
- `tests/`: Unit and integration tests.
- `.github/workflows/ci.yml`: Lint + full test pipeline.

## Quick Start

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Train Model

```bash
python -m src.train
```

This saves:

- `models/model.pkl`
- `models/scaler.pkl`
- `models/threshold.json`

## Tune Threshold (Without Retraining)

```bash
python -m src.tune_threshold --data data/creditcard.csv --metric f1
```

## Production Trust Check

Run an out-of-time check (latest transactions as test), plus threshold optimization by business cost:

```bash
python -m src.trust_check --data data/creditcard.csv --cost-fp 1 --cost-fn 12
```

This writes:

- `models/trust_report.json`

Use this report to validate:

- How your current serving threshold performs on recent data.
- Which threshold is best for `F1`.
- Which threshold is best for your business loss profile (`false_negative` usually more expensive).

## Run API

```bash
uvicorn api:app --host 127.0.0.1 --port 5055 --reload
```

Then open:

- `http://127.0.0.1:5055/` for the website
- `http://127.0.0.1:5055/docs` for Swagger API docs

## Practical Fraud Decision Endpoint

Use this endpoint when you have real card/transaction context and want business decisions:

- `POST /assess-transaction`
- Output:
- `risk_score` (0-100)
- `risk_band` (`low`, `medium`, `high`)
- `decision` (`approve`, `manual_review`, `block`)
- `recommended_actions` and detailed reason list
- Profile:
- `ma` (default): tuned for Moroccan traffic patterns and MAD amounts.
- `global`: stricter generic thresholds.

Example:

```json
{
  "card_number": "4111111111111111",
  "expiry_month": 12,
  "expiry_year": 2030,
  "cvv": "123",
  "amount": 120.5,
  "currency": "USD",
  "billing_country": "US",
  "ip_country": "US",
  "card_country": "US",
  "is_3ds_authenticated": true,
  "attempts_last_24h": 1,
  "chargebacks_last_90d": 0,
  "email_age_days": 420,
  "hour_local": 14,
  "is_weekend": false,
  "is_new_device": false,
  "device_changes_last_7d": 0,
  "ip_risk_score": 20,
  "amount_7d_avg": 750.0,
  "amount_7d_std": 220.0,
  "merchant_category": "grocery",
  "profile": "ma"
}
```

Note: This endpoint is a starter risk engine for transaction risk scoring. It does not prove whether a card is real by itself; use processor/issuer checks for that.

### Sample Request

```json
{
  "values": {
    "V1": 0.2,
    "V2": -0.4,
    "V3": 1.1,
    "V4": -0.1,
    "V5": 0.0,
    "V6": 0.3,
    "V7": -0.2,
    "V8": 0.1,
    "V9": -0.4,
    "V10": 0.7,
    "V11": -0.3,
    "V12": 0.6,
    "V13": 0.2,
    "V14": -0.8,
    "V15": 0.1,
    "V16": -0.2,
    "V17": 0.1,
    "V18": 0.0,
    "V19": 0.2,
    "V20": -0.1,
    "V21": 0.3,
    "V22": 0.2,
    "V23": -0.2,
    "V24": 0.1,
    "V25": 0.0,
    "V26": -0.1,
    "V27": 0.2,
    "V28": -0.1,
    "Time": 40213,
    "Amount": 129.5
  }
}
```

## Quality Checks

```bash
python -m ruff check src tests api
python -m pytest tests -v
```
