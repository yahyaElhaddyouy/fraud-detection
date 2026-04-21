from pathlib import Path

import joblib
import numpy as np
import pytest
from sklearn.metrics import average_precision_score
from src.preprocess import load_data, engineer_features, split_and_resample

AUC_PR_THRESHOLD = 0.80
MODEL_PATH = Path("models/model.pkl")
DATA_PATH = Path("data/creditcard.csv")

def test_model_meets_auc_threshold():
    if not MODEL_PATH.exists() or not DATA_PATH.exists():
        pytest.skip("Model/data artifacts are not committed; train locally to run quality tests.")

    model = joblib.load(MODEL_PATH)

    df = load_data(DATA_PATH)
    df = engineer_features(df)
    _, X_test, _, y_test, _ = split_and_resample(df, save_scaler=False)

    y_prob = model.predict_proba(X_test)[:, 1]
    auc_pr = average_precision_score(y_test, y_prob)

    print(f"\nModel AUC-PR: {auc_pr:.4f} (threshold: {AUC_PR_THRESHOLD})")
    assert auc_pr >= AUC_PR_THRESHOLD, \
        f"Model quality too low: AUC-PR={auc_pr:.4f} < {AUC_PR_THRESHOLD}"

def test_model_output_shape():
    if not MODEL_PATH.exists():
        pytest.skip("Model artifact is not committed; train locally to run quality tests.")

    model = joblib.load(MODEL_PATH)
    X_dummy = np.random.randn(10, 30)
    preds = model.predict_proba(X_dummy)
    assert preds.shape == (10, 2)

def test_model_output_probabilities():
    if not MODEL_PATH.exists():
        pytest.skip("Model artifact is not committed; train locally to run quality tests.")

    model = joblib.load(MODEL_PATH)
    X_dummy = np.random.randn(10, 30)
    preds = model.predict_proba(X_dummy)
    assert (preds >= 0).all() and (preds <= 1).all()
