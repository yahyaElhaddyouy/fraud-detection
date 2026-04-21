from __future__ import annotations

from typing import Dict, Iterable, Sequence

import numpy as np
from sklearn.metrics import (
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def threshold_metrics(y_true: Sequence[int], y_prob: Sequence[float], threshold: float) -> Dict[str, float]:
    y_true_arr = np.asarray(y_true)
    y_prob_arr = np.asarray(y_prob)
    y_pred = (y_prob_arr >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(y_true_arr, y_pred).ravel()

    return {
        "threshold": float(threshold),
        "auc_pr": float(average_precision_score(y_true_arr, y_prob_arr)),
        "f1": float(f1_score(y_true_arr, y_pred, zero_division=0)),
        "precision": float(precision_score(y_true_arr, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true_arr, y_pred, zero_division=0)),
        "true_negatives": float(tn),
        "false_positives": float(fp),
        "false_negatives": float(fn),
        "true_positives": float(tp),
    }


def find_best_threshold(
    y_true: Sequence[int],
    y_prob: Sequence[float],
    target_metric: str = "f1",
    candidate_thresholds: Iterable[float] | None = None,
) -> Dict[str, float]:
    if candidate_thresholds is None:
        candidate_thresholds = np.arange(0.05, 0.96, 0.05)

    candidate_results = [
        threshold_metrics(y_true=y_true, y_prob=y_prob, threshold=float(threshold))
        for threshold in candidate_thresholds
    ]

    if target_metric not in candidate_results[0]:
        raise ValueError(f"Unsupported target metric: {target_metric}")

    best = max(
        candidate_results,
        key=lambda item: (item[target_metric], item["recall"], -item["false_positives"]),
    )
    return best


def find_threshold_by_cost(
    y_true: Sequence[int],
    y_prob: Sequence[float],
    cost_false_positive: float = 1.0,
    cost_false_negative: float = 10.0,
    candidate_thresholds: Iterable[float] | None = None,
) -> Dict[str, float]:
    if candidate_thresholds is None:
        candidate_thresholds = np.arange(0.05, 0.96, 0.05)

    if cost_false_positive < 0 or cost_false_negative < 0:
        raise ValueError("Costs must be non-negative.")

    best_result = None
    best_cost = float("inf")
    for threshold in candidate_thresholds:
        result = threshold_metrics(y_true=y_true, y_prob=y_prob, threshold=float(threshold))
        expected_cost = (
            result["false_positives"] * float(cost_false_positive)
            + result["false_negatives"] * float(cost_false_negative)
        )
        if expected_cost < best_cost:
            best_cost = expected_cost
            best_result = result

    if best_result is None:
        raise RuntimeError("No threshold candidates were evaluated.")

    return {
        **best_result,
        "cost_false_positive": float(cost_false_positive),
        "cost_false_negative": float(cost_false_negative),
        "expected_cost": float(best_cost),
    }
