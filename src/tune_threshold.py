import argparse
import json
from pathlib import Path

import joblib

from src.evaluate import find_best_threshold
from src.preprocess import engineer_features, load_data, split_and_resample


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Tune fraud probability threshold on evaluation split.")
    parser.add_argument("--data", default="data/creditcard.csv", help="Path to training/eval CSV data.")
    parser.add_argument(
        "--metric",
        default="f1",
        choices=["f1", "precision", "recall", "auc_pr"],
        help="Metric to optimize when selecting threshold.",
    )
    parser.add_argument(
        "--output",
        default="models/threshold.json",
        help="Path to write threshold configuration JSON.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    model = joblib.load("models/model.pkl")

    df = load_data(args.data)
    df = engineer_features(df)
    _, x_test, _, y_test, _ = split_and_resample(df, save_scaler=False)
    y_prob = model.predict_proba(x_test)[:, 1]

    best = find_best_threshold(y_true=y_test, y_prob=y_prob, target_metric=args.metric)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as threshold_file:
        json.dump(
            {
                "threshold": best["threshold"],
                "selection_metric": args.metric,
                "metrics": {
                    "auc_pr": best["auc_pr"],
                    "f1": best["f1"],
                    "precision": best["precision"],
                    "recall": best["recall"],
                },
            },
            threshold_file,
            indent=2,
        )

    print(f"Saved threshold {best['threshold']:.2f} to {output_path}")
    print(
        f"Metrics at threshold: auc_pr={best['auc_pr']:.4f}, "
        f"f1={best['f1']:.4f}, precision={best['precision']:.4f}, recall={best['recall']:.4f}"
    )


if __name__ == "__main__":
    main()
