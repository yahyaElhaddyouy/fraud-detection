import pandas as pd
import numpy as np
from src.preprocess import engineer_features, split_and_resample

def make_dummy_df(n=1000):
    df = pd.DataFrame({
        'Time': np.random.randint(0, 172800, n),
        'Amount': np.random.uniform(0.01, 5000, n),
        'Class': np.where(np.arange(n) < 10, 1, 0)
    })
    for i in range(1, 29):
        df[f'V{i}'] = np.random.randn(n)
    return df

def test_amount_log_created():
    df = make_dummy_df()
    result = engineer_features(df)
    assert 'Amount_log' in result.columns

def test_hour_column_created():
    df = make_dummy_df()
    result = engineer_features(df)
    assert 'Hour' in result.columns

def test_original_columns_dropped():
    df = make_dummy_df()
    result = engineer_features(df)
    assert 'Amount' not in result.columns
    assert 'Time' not in result.columns

def test_hour_range():
    df = make_dummy_df()
    result = engineer_features(df)
    assert result['Hour'].between(0, 23).all()

def test_amount_log_positive():
    df = make_dummy_df()
    result = engineer_features(df)
    assert (result['Amount_log'] >= 0).all()

def test_split_shapes():
    df = make_dummy_df()
    df = engineer_features(df)
    X_train, X_test, y_train, y_test, scaler = split_and_resample(df, save_scaler=False)
    assert X_train.shape[0] > 0
    assert X_test.shape[0] > 0

def test_smote_balances_classes():
    df = make_dummy_df()
    df = engineer_features(df)
    X_train, X_test, y_train, y_test, scaler = split_and_resample(df, save_scaler=False)
    fraud = y_train.sum()
    normal = (y_train == 0).sum()
    assert fraud == normal
