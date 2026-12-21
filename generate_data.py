import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# region: (sales rep, base monthly revenue)
REGIONS = {
    "Bangalore": ("Ravi", 45000),
    "Chennai": ("Anita", 38000),
    "Mumbai": ("Suresh", 52000),
    "Delhi": ("Priya", 61000),
    "Kolkata": ("Deepak", 35000),
}
FESTIVE = {10: 1.25, 11: 1.35, 12: 1.20}  # month number -> sales multiplier

months = pd.period_range("2024-01", periods=24, freq="M")

rows = []
for region, (rep, base) in REGIONS.items():
    for i, period in enumerate(months):
        trend = 1 + 0.015 * i                    # about 1.5% growth per month
        season = FESTIVE.get(period.month, 1.0)  # festive bump
        noise = rng.normal(1.0, 0.05)            # random variation
        revenue = round(base * trend * season * noise)
        units = round(revenue / rng.normal(375, 15))
        rows.append({
            "Region": region,
            "Month": str(period),
            "Sales Rep": rep,
            "Units Sold": units,
            "Revenue": revenue,
        })

df = pd.DataFrame(rows)
df["Units Sold"] = df["Units Sold"].astype("Int64")
df["Revenue"] = df["Revenue"].astype(object)

# Mess 1: inconsistent region text (extra spaces, lowercase)
messy = rng.random(len(df)) < 0.20
df.loc[messy, "Region"] = df.loc[messy, "Region"].apply(lambda r: f" {r.lower()} ")

# Mess 2: missing numbers (blank units, "N/A" revenue)
idx = rng.choice(len(df), size=10, replace=False)
df.loc[idx[:5], "Units Sold"] = pd.NA
df.loc[idx[5:], "Revenue"] = "N/A"

# Mess 3: duplicate rows; two copies also lose their Sales Rep
dups = df.sample(4, random_state=1).copy()
dups.iloc[:2, dups.columns.get_loc("Sales Rep")] = None
df = pd.concat([df, dups]).sample(frac=1, random_state=7).reset_index(drop=True)

df.to_csv("data/sales_history.csv", index=False)
print(f"Wrote {len(df)} rows to data/sales_history.csv")
