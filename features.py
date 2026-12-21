import sqlite3
import pandas as pd

FESTIVE_MONTHS = [10, 11, 12]


def build_features(data):
    """Turn cleaned sales rows into a model-ready feature table."""
    df = data.copy()
    df["Month"] = pd.to_datetime(df["Month"])
    df = df.sort_values(["Region", "Month"]).reset_index(drop=True)

    df["month_num"] = df["Month"].dt.month
    df["is_festive"] = df["month_num"].isin(FESTIVE_MONTHS).astype(int)
    prev_month = (df["month_num"] - 2) % 12 + 1
    df["prev_festive"] = prev_month.isin(FESTIVE_MONTHS).astype(int)

    by_region = df.groupby("Region")["Revenue"]
    df["lag_1"] = by_region.shift(1)
    df["rolling_3"] = by_region.transform(lambda s: s.shift(1).rolling(3).mean())

    df = df.dropna(subset=["lag_1", "rolling_3"]).reset_index(drop=True)
    return df


if __name__ == "__main__":
    conn = sqlite3.connect("sales_data.db")
    data = pd.read_sql("SELECT * FROM sales_data", conn)
    features = build_features(data)
    print(features.head(8))
    print(features.shape)
