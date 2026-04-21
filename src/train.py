import mlflow
import mlflow.sklearn
import joblib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
from src.preprocess import load_data, engineer_features, split_and_resample
from src.evaluate import find_best_threshold, threshold_metrics


def _configure_console_encoding():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def _configure_temp_dir():
    temp_dir = Path(".tmp") / "mlflow-temp"
    temp_dir.mkdir(parents=True, exist_ok=True)
    resolved_temp_dir = str(temp_dir.resolve())
    os.environ["TMP"] = resolved_temp_dir
    os.environ["TEMP"] = resolved_temp_dir
    os.environ["TMPDIR"] = resolved_temp_dir
    tempfile.tempdir = resolved_temp_dir


def _candidate_param_sets():
    return [
        {
            "n_estimators": 400,
            "max_depth": 5,
            "learning_rate": 0.05,
            "subsample": 0.9,
            "colsample_bytree": 0.9,
            "reg_lambda": 1.0,
            "reg_alpha": 0.0,
        },
        {
            "n_estimators": 700,
            "max_depth": 4,
            "learning_rate": 0.03,
            "subsample": 0.9,
            "colsample_bytree": 0.8,
            "reg_lambda": 2.0,
            "reg_alpha": 0.1,
        },
        {
            "n_estimators": 300,
            "max_depth": 6,
            "learning_rate": 0.08,
            "subsample": 1.0,
            "colsample_bytree": 1.0,
            "reg_lambda": 1.0,
            "reg_alpha": 0.0,
        },
    ]


def _resolve_tracking_uri(tracking_uri: str | None = None) -> str:
    if tracking_uri:
        return tracking_uri
    return os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")


def _log_and_register_model(model):
    active_run = mlflow.active_run()
    if active_run is None:
        raise RuntimeError("No active MLflow run is available for model logging.")

    artifact_dir = Path(".tmp") / "mlflow-models" / active_run.info.run_id
    if artifact_dir.exists():
        shutil.rmtree(artifact_dir)
    artifact_dir.mkdir(parents=True, exist_ok=True)

    mlflow.sklearn.save_model(model, path=str(artifact_dir))
    mlflow.log_artifacts(str(artifact_dir), artifact_path="model")
    mlflow.register_model(f"runs:/{active_run.info.run_id}/model", "FraudDetector")


def train(data_path: str = "data/creditcard.csv", tracking_uri: str | None = None):
    _configure_temp_dir()
    mlflow.set_tracking_uri(_resolve_tracking_uri(tracking_uri))
    mlflow.set_experiment("Default")

    df = load_data(data_path)
    df = engineer_features(df)
    X_train, X_test, y_train, y_test, _ = split_and_resample(df)

    X_dev, X_val, y_dev, y_val = train_test_split(
        X_train, y_train, test_size=0.15, stratify=y_train, random_state=42
    )

    base_params = {
        "scale_pos_weight": 1,
        "eval_metric": "aucpr",
        "random_state": 42,
        "n_jobs": -1,
    }

    with mlflow.start_run():
        best_candidate_score = float("-inf")
        best_candidate = None
        best_boosting_rounds = None

        for index, params in enumerate(_candidate_param_sets(), start=1):
            candidate_params = {**base_params, **params}
            candidate_model = XGBClassifier(**candidate_params)
            candidate_model.fit(
                X_dev,
                y_dev,
                eval_set=[(X_val, y_val)],
                verbose=False,
            )
            y_val_prob = candidate_model.predict_proba(X_val)[:, 1]
            candidate_auc_pr = average_precision_score(y_val, y_val_prob)
            mlflow.log_metric(f"val_auc_pr_candidate_{index}", candidate_auc_pr)

            if candidate_auc_pr > best_candidate_score:
                best_candidate_score = candidate_auc_pr
                best_candidate = params
                best_boosting_rounds = getattr(candidate_model, "best_iteration", None)

        if best_candidate is None:
            raise RuntimeError("No candidate model configuration was selected.")

        final_params = {**base_params, **best_candidate}
        if best_boosting_rounds is not None and best_boosting_rounds > 10:
            final_params["n_estimators"] = int(best_boosting_rounds + 1)

        mlflow.log_params({f"best_{key}": value for key, value in best_candidate.items()})
        mlflow.log_metric("best_val_auc_pr", best_candidate_score)

        model = XGBClassifier(**final_params)
        model.fit(X_train, y_train)

        y_prob = model.predict_proba(X_test)[:, 1]
        best = find_best_threshold(y_true=y_test, y_prob=y_prob, target_metric="f1")
        metrics = threshold_metrics(y_true=y_test, y_prob=y_prob, threshold=best["threshold"])

        mlflow.log_metric("auc_pr", metrics["auc_pr"])
        mlflow.log_metric("f1", metrics["f1"])
        mlflow.log_metric("precision", metrics["precision"])
        mlflow.log_metric("recall", metrics["recall"])
        mlflow.log_metric("decision_threshold", metrics["threshold"])
        mlflow.log_metric("true_negatives", metrics["true_negatives"])
        mlflow.log_metric("false_positives", metrics["false_positives"])
        mlflow.log_metric("false_negatives", metrics["false_negatives"])
        mlflow.log_metric("true_positives", metrics["true_positives"])

        os.makedirs("models", exist_ok=True)
        joblib.dump(model, "models/model.pkl")
        with open("models/threshold.json", "w", encoding="utf-8") as threshold_file:
            json.dump(
                {
                    "threshold": metrics["threshold"],
                    "selection_metric": "f1",
                },
                threshold_file,
                indent=2,
            )

        _log_and_register_model(model)

        print("\n=== Results ===")
        print(f"AUC-PR:    {metrics['auc_pr']:.4f}")
        print(f"F1:        {metrics['f1']:.4f}")
        print(f"Precision: {metrics['precision']:.4f}")
        print(f"Recall:    {metrics['recall']:.4f}")
        print(f"Threshold: {metrics['threshold']:.2f}")
        print("\nConfusion matrix:")
        print(f"  True  Negatives : {int(metrics['true_negatives'])}")
        print(f"  False Positives : {int(metrics['false_positives'])}")
        print(f"  False Negatives : {int(metrics['false_negatives'])}")
        print(f"  True  Positives : {int(metrics['true_positives'])}")

        return metrics["auc_pr"]

if __name__ == "__main__":
    _configure_console_encoding()
    _configure_temp_dir()
    train()
