
import pandas as pd

# 1. Load monthly data
df = pd.read_csv("data/monthly_data.csv")

df["Date"] = pd.to_datetime(df["Date"])
df = df.set_index("Date").sort_index()

series = df["mean"]

# 2. Use the last available observation
last_value = series.iloc[-1]

# 3. Predict next three months
future_dates = pd.date_range(
    start=series.index[-1] + pd.offsets.MonthEnd(1),
    periods=3,
    freq="ME"
)

forecast = pd.Series(
    [last_value] * 3,
    index=future_dates,
    name="Forecasted System Load"
)

# 4. Display predictions
print("\nFINAL BASELINE FORECAST")
print(forecast)

# 5. Save predictions
forecast.to_csv("data/final_uac_forecast.csv")

print("\nFinal forecast saved successfully!")
