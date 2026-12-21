import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error

from features import build_features

FEATURES = ["is_festive", "prev_festive", "lag_1", "rolling_3"]
TARGET = "Revenue"
SPLIT_DATE = "2025-07-01"  # train on the past, test on the future


def split_by_time(df):
    """Everything before SPLIT_DATE trains the model; the rest tests it."""
    train = df[df["Month"] < SPLIT_DATE]
    test = df[df["Month"] >= SPLIT_DATE]
    return train, test


def score(name, actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = root_mean_squared_error(actual, predicted)
    print(f"{name:<18} MAE: {mae:>9,.0f}   RMSE: {rmse:>9,.0f}")


if __name__ == "__main__":
    conn = sqlite3.connect("sales_data.db")
    data = pd.read_sql("SELECT * FROM sales_data", conn)
    df = build_features(data)

    train, test = split_by_time(df)
    print(f"Train rows: {len(train)}   Test rows: {len(test)}")

    # Baseline: predict that this month equals last month
    score("Naive (last month)", test[TARGET], test["lag_1"])

    # Linear regression
    model = LinearRegression()
    model.fit(train[FEATURES], train[TARGET])
    predictions = model.predict(test[FEATURES])
    score("Linear regression", test[TARGET], predictions)
