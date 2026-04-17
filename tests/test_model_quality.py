import pytest
import joblib
import numpy as np
from sklearn.metrics import average_precision_score
from src.preprocess import load_data, engineer_features, split_and_resample

AUC_PR_THRESHOLD = 0.80

def test_model_meets_auc_threshold():
    model = joblib.load("models/model.pkl")
    scaler = joblib.load("models/scaler.pkl")

    df = load_data("data/creditcard.csv")
    df = engineer_features(df)
    _, X_test, _, y_test, _ = split_and_resample(df)

    y_prob = model.predict_proba(X_test)[:, 1]
    auc_pr = average_precision_score(y_test, y_prob)

    print(f"\nModel AUC-PR: {auc_pr:.4f} (threshold: {AUC_PR_THRESHOLD})")
    assert auc_pr >= AUC_PR_THRESHOLD, \
        f"Model quality too low: AUC-PR={auc_pr:.4f} < {AUC_PR_THRESHOLD}"

def test_model_output_shape():
    model = joblib.load("models/model.pkl")
    X_dummy = np.random.randn(10, 30)
    preds = model.predict_proba(X_dummy)
    assert preds.shape == (10, 2)

def test_model_output_probabilities():
    model = joblib.load("models/model.pkl")
    X_dummy = np.random.randn(10, 30)
    preds = model.predict_proba(X_dummy)
    assert (preds >= 0).all() and (preds <= 1).all()