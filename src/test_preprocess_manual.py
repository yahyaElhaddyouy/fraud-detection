from src.preprocess import load_data, engineer_features, split_and_resample

df = load_data("data/creditcard.csv")
print(f"Loaded: {df.shape}")

df = engineer_features(df)
print(f"After feature engineering: {df.shape}")
print(f"New columns: {[c for c in df.columns if c not in [f'V{i}' for i in range(1,29)] + ['Class']]}")

X_train, X_test, y_train, y_test, scaler = split_and_resample(df)
print(f"\nTrain size: {X_train.shape}")
print(f"Test size:  {X_test.shape}")
print(f"Train fraud ratio after SMOTE: {y_train.mean() * 100:.1f}%")
print(f"Test fraud ratio (original):   {y_test.mean() * 100:.4f}%")