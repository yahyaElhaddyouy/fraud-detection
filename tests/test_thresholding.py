import numpy as np

from src.evaluate import find_best_threshold, threshold_metrics


def test_threshold_metrics_has_expected_fields():
    y_true = np.array([0, 0, 1, 1])
    y_prob = np.array([0.1, 0.4, 0.6, 0.9])

    metrics = threshold_metrics(y_true=y_true, y_prob=y_prob, threshold=0.5)

    assert {"auc_pr", "f1", "precision", "recall", "threshold"} <= set(metrics.keys())
    assert metrics["threshold"] == 0.5
    assert 0.0 <= metrics["f1"] <= 1.0


def test_find_best_threshold_returns_candidate_value():
    y_true = np.array([0, 0, 0, 1, 1, 1])
    y_prob = np.array([0.05, 0.2, 0.4, 0.45, 0.8, 0.9])
    candidates = [0.3, 0.5, 0.7]

    best = find_best_threshold(y_true=y_true, y_prob=y_prob, candidate_thresholds=candidates)

    assert best["threshold"] in candidates
    assert 0.0 <= best["precision"] <= 1.0
