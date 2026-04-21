import numpy as np
import pandas as pd

from src.evaluate import find_threshold_by_cost
from src.trust_check import chronological_split


def test_find_threshold_by_cost_respects_cost_tradeoff():
    y_true = np.array([0, 0, 0, 1, 1, 1])
    y_prob = np.array([0.05, 0.2, 0.4, 0.45, 0.8, 0.9])

    fp_heavy = find_threshold_by_cost(y_true=y_true, y_prob=y_prob, cost_false_positive=10, cost_false_negative=1)
    fn_heavy = find_threshold_by_cost(y_true=y_true, y_prob=y_prob, cost_false_positive=1, cost_false_negative=10)

    assert fp_heavy["threshold"] >= fn_heavy["threshold"]


def test_chronological_split_orders_by_time():
    df = pd.DataFrame(
        {
            "Time": [5, 1, 3, 2, 4],
            "Class": [0, 1, 0, 1, 0],
        }
    )
    train_df, test_df = chronological_split(df, time_col="Time", test_fraction=0.4)

    assert train_df["Time"].tolist() == [1, 2, 3]
    assert test_df["Time"].tolist() == [4, 5]
