import sqlite3
import pandas as pd
from sklearn.linear_model import LinearRegression

from features import build_features, FESTIVE_MONTHS
from model import FEATURES, TARGET


def make_forecast(data):
    """Train on all history, then predict next month's revenue per region."""
    history = build_features(data)
    lin_reg = LinearRegression()
    lin_reg.fit(history[FEATURES], history[TARGET])

    raw = data.copy()
    raw["Month"] = pd.to_datetime(raw["Month"])

    rows = []
    for region, group in raw.sort_values("Month").groupby("Region"):
        last_month = group["Month"].max()
        next_month = last_month + pd.DateOffset(months=1)
        rows.append({
            "Region": region,
            "Month": next_month.strftime("%Y-%m"),
            "is_festive": int(next_month.month in FESTIVE_MONTHS),
            "prev_festive": int(last_month.month in FESTIVE_MONTHS),
            "lag_1": group["Revenue"].iloc[-1],
            "rolling_3": group["Revenue"].tail(3).mean(),
        })

    future = pd.DataFrame(rows)
    future["Forecast"] = lin_reg.predict(future[FEATURES]).round()
    return future[["Region", "Month", "Forecast"]]


def save_forecast(forecast):
    """Write the forecast to its own table; it is rebuilt on every run."""
    conn = sqlite3.connect("sales_data.db")
    forecast.to_sql("forecast", conn, if_exists="replace", index=False)
    conn.close()
