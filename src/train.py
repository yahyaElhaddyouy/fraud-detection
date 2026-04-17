import mlflow
import mlflow.sklearn
import joblib
import numpy as np
from xgboost import XGBClassifier
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
    confusion_matrix
)
from src.preprocess import load_data, engineer_features, split_and_resample

def train(data_path: str = "data/creditcard.csv"):
    df = load_data(data_path)
    df = engineer_features(df)
    X_train, X_test, y_train, y_test, scaler = split_and_resample(df)

    params = {
        "n_estimators": 200,
        "max_depth": 6,
        "learning_rate": 0.1,
        "scale_pos_weight": 1,
        "eval_metric": "aucpr",
        "random_state": 42
    }

    with mlflow.start_run():
        mlflow.log_params(params)

        model = XGBClassifier(**params)
        model.fit(X_train, y_train)

        y_prob = model.predict_proba(X_test)[:, 1]
        y_pred = (y_prob >= 0.5).astype(int)

        auc_pr    = average_precision_score(y_test, y_prob)
        f1        = f1_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred)
        recall    = recall_score(y_test, y_pred)
        cm        = confusion_matrix(y_test, y_pred)

        mlflow.log_metric("auc_pr",    auc_pr)
        mlflow.log_metric("f1",        f1)
        mlflow.log_metric("precision", precision)
        mlflow.log_metric("recall",    recall)

        mlflow.sklearn.log_model(
            model,
            artifact_path="model",
            registered_model_name="FraudDetector"
        )

        joblib.dump(model, "models/model.pkl")

        print(f"\n=== Results ===")
        print(f"AUC-PR:    {auc_pr:.4f}")
        print(f"F1:        {f1:.4f}")
        print(f"Precision: {precision:.4f}")
        print(f"Recall:    {recall:.4f}")
        print(f"\nConfusion matrix:")
        print(f"  True  Negatives : {cm[0][0]}")
        print(f"  False Positives : {cm[0][1]}")
        print(f"  False Negatives : {cm[1][0]}")
        print(f"  True  Positives : {cm[1][1]}")

        return auc_pr

if __name__ == "__main__":
    mlflow.set_tracking_uri("http://localhost:5000")
    train()