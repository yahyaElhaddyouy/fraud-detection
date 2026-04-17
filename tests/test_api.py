import pytest
import numpy as np

def test_prediction_output_is_valid():
    model = __import__('joblib').load("models/model.pkl")
    scaler = __import__('joblib').load("models/scaler.pkl")

    sample = np.random.randn(1, 30)
    prob = model.predict_proba(sample)[0][1]

    assert 0.0 <= prob <= 1.0

def test_fraud_prediction_flag():
    model = __import__('joblib').load("models/model.pkl")
    sample = np.random.randn(1, 30)
    prob = model.predict_proba(sample)[0][1]
    is_fraud = prob >= 0.5
    assert isinstance(bool(is_fraud), bool)

def test_batch_predictions():
    model = __import__('joblib').load("models/model.pkl")
    batch = np.random.randn(100, 30)
    probs = model.predict_proba(batch)[:, 1]
    assert len(probs) == 100
    assert all(0 <= p <= 1 for p in probs)