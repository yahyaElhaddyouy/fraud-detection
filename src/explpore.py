import pandas as pd
import numpy as np

df = pd.read_csv("data/creditcard.csv")

print("=== Shape ===")
print(df.shape)

print("\n=== Class distribution ===")
print(df['Class'].value_counts())
print(f"Fraud ratio: {df['Class'].mean() * 100:.4f}%")

print("\n=== Missing values ===")
print(df.isnull().sum().sum(), "missing values")

print("\n=== Amount stats ===")
print(df['Amount'].describe())

print("\n=== Sample rows ===")
print(df.head(3))