# Sales ETL Pipeline and Revenue Forecast

An end-to-end data project: messy regional sales data is extracted, cleaned, loaded into SQLite, used to train a forecasting model, and visualised in Power BI.

![Dashboard](images/dashboard.png)

## What it does

1. **Extract** reads 24 months of sales data for 5 Indian regions from a CSV file.
2. **Transform** cleans it: standardises text, removes duplicates, drops rows with no sales rep, and fills missing numbers by interpolating within each region.
3. **Load** writes the clean data to a SQLite table (`sales_data`).
4. **Forecast** builds time-series features, trains a model, and writes next-month revenue per region to a second table (`forecast`).
5. **Visualise** connects Power BI to the database over ODBC to plot actual vs forecast revenue.

## Architecture

```text
generate_data.py -> data/sales_history.csv
                          |
 extract.py -> transform.py -> load.py -> sales_data.db (sales_data)
                                              |
                              features.py -> forecast.py -> sales_data.db (forecast)
                                              |
                                  Power BI (ODBC) -> dashboard
```

| File | Purpose |
| --- | --- |
| `generate_data.py` | Creates the synthetic, deliberately messy dataset |
| `extract.py` | Reads the CSV |
| `transform.py` | Cleaning functions |
| `load.py` | Writes to SQLite |
| `features.py` | Lag, rolling and festive-season features |
| `model.py` | Time-based train/test split and model evaluation |
| `forecast.py` | Trains on all data and predicts the next month |
| `main.py` | Runs the whole pipeline |

## Data

The data is synthetic (5 regions x 24 months, 2024-01 to 2025-12), with a growth trend and a festive-season boost in October to December. It is deliberately messy: inconsistent casing and spacing, blank and "N/A" values, and duplicated rows. The raw file has 124 rows and the cleaned data has 120 (24 per region).

## Model

- **Features:** `is_festive`, `prev_festive`, `lag_1` (last month's revenue), `rolling_3` (average of the previous 3 months). Lag features are shifted so the model never sees the month it is predicting.
- **Split:** by time, not randomly. Training uses data before 2025-07-01 (75 rows) and testing uses 2025-07-01 onwards (30 rows).
- **Models compared:** a naive baseline (predict last month's revenue) and Linear Regression.

| Model | MAE | RMSE |
| --- | --- | --- |
| Naive baseline | 6,626 | 9,016 |
| Linear Regression | 5,120 | 6,269 |

Linear Regression beats the naive baseline by about 23% on MAE.

## Findings along the way

- Filling missing values with the column mean distorted the data (one region's revenue was filled with a value about half its neighbours'). Switching to per-region interpolation improved both models.
- January forecasts were 15-25% too high because the previous month's festive-season revenue inflated the lag features. Adding a `prev_festive` flag fixed most of this.

## How to run

```bash
git clone https://github.com/Chiranjeevi96/ETL-Pipeline.git
cd ETL-Pipeline
python -m venv venv
venv\Scripts\activate
pip install pandas numpy scikit-learn
python generate_data.py
python main.py
python model.py
```

`main.py` creates `sales_data.db`. If you run it again, delete the database first (`Remove-Item sales_data.db` in PowerShell), otherwise the rows are appended a second time.

### Power BI

Install a SQLite ODBC driver and create a DSN (this project used `SalesDataDB`). In Power BI choose Get data > ODBC, open Advanced options, and use:

```sql
SELECT Region, Month, Revenue AS Actual,
       CASE WHEN Month = (SELECT MAX(Month) FROM sales_data) THEN Revenue END AS Forecast
FROM sales_data
UNION ALL
SELECT Region, Month, NULL, Forecast FROM forecast
```

The report is saved as `sales_dashboard.pbix`.

## Limitations

- The data is synthetic, so results show that the pipeline works, not real-world accuracy.
- The training window contains only one festive season, so the model has little evidence about seasonality.
- Linear Regression on about 100 rows is simple. More data would be needed for stronger models.
- The pipeline is not idempotent: re-running `main.py` without deleting the database appends duplicate rows.
- Forecasts are trained only on the current batch of data, with no retraining schedule.

## Tech stack

Python, pandas, NumPy, scikit-learn, SQLite, SQL, Power BI, Git.
