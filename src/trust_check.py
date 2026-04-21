from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Tuple

import joblib
import pandas as pd

from src.evaluate import find_best_threshold, find_threshold_by_cost, threshold_metrics
from src.preprocess import engineer_features, load_data


def chronological_split(df: pd.DataFrame, time_col: str, test_fraction: float) -> Tuple[pd.DataFrame, pd.DataFrame]:
    if time_col not in df.columns:
        raise ValueError(f"Missing time column '{time_col}' required for out-of-time split.")
    if not 0 < test_fraction < 1:
        raise ValueError("test_fraction must be between 0 and 1.")

    ordered = df.sort_values(time_col).reset_index(drop=True)
    split_index = int(len(ordered) * (1 - test_fraction))
    split_index = max(1, min(split_index, len(ordered) - 1))
    return ordered.iloc[:split_index].copy(), ordered.iloc[split_index:].copy()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run production trust checks on a trained fraud model.")
    parser.add_argument("--data", default="data/creditcard.csv", help="Dataset CSV path.")
    parser.add_argument("--model", default="models/model.pkl", help="Trained model path.")
    parser.add_argument("--scaler", default="models/scaler.pkl", help="Scaler path.")
    parser.add_argument("--threshold-config", default="models/threshold.json", help="Saved threshold JSON path.")
    parser.add_argument("--time-col", default="Time", help="Chronological column for out-of-time split.")
    parser.add_argument("--test-fraction", type=float, default=0.2, help="Latest fraction used as OOT test.")
    parser.add_argument("--cost-fp", type=float, default=1.0, help="Cost of a false positive.")
    parser.add_argument("--cost-fn", type=float, default=12.0, help="Cost of a false negative.")
    parser.add_argument("--output", default="models/trust_report.json", help="Output JSON report path.")
    return parser.parse_args()


def load_threshold(path: Path) -> float:
    if not path.exists():
        return 0.5
    with path.open("r", encoding="utf-8") as threshold_file:
        payload = json.load(threshold_file)
    return float(payload.get("threshold", 0.5))


def main() -> None:
    args = parse_args()

    model = joblib.load(args.model)
    scaler = joblib.load(args.scaler)
    serving_threshold = load_threshold(Path(args.threshold_config))

    raw_df = load_data(args.data)
    _, oot_df = chronological_split(raw_df, time_col=args.time_col, test_fraction=args.test_fraction)
    oot_features = engineer_features(oot_df)

    x_oot = oot_features.drop(columns=["Class"])
    y_oot = oot_features["Class"]
    x_oot_scaled = scaler.transform(x_oot)
    y_prob = model.predict_proba(x_oot_scaled)[:, 1]

    metrics_serving = threshold_metrics(y_true=y_oot, y_prob=y_prob, threshold=serving_threshold)
    best_f1 = find_best_threshold(y_true=y_oot, y_prob=y_prob, target_metric="f1")
    best_cost = find_threshold_by_cost(
        y_true=y_oot,
        y_prob=y_prob,
        cost_false_positive=args.cost_fp,
        cost_false_negative=args.cost_fn,
    )

    report = {
        "dataset_rows": int(len(raw_df)),
        "oot_rows": int(len(oot_df)),
        "serving_threshold_metrics": metrics_serving,
        "best_f1_threshold_metrics": best_f1,
        "best_cost_threshold_metrics": best_cost,
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=2)

    print(f"Out-of-time rows: {len(oot_df)}")
    print(f"Serving threshold ({serving_threshold:.2f}) AUC-PR: {metrics_serving['auc_pr']:.4f}")
    print(f"Best F1 threshold: {best_f1['threshold']:.2f} (F1={best_f1['f1']:.4f})")
    print(
        "Best cost threshold: "
        f"{best_cost['threshold']:.2f} (expected_cost={best_cost['expected_cost']:.2f}, "
        f"fp_cost={args.cost_fp}, fn_cost={args.cost_fn})"
    )
    print(f"Trust report saved to {output_path}")


if __name__ == "__main__":
    main()
