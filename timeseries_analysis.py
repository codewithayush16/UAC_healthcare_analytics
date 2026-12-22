
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load KPI dataset
df = pd.read_csv("data/uac_kpi_analysis.csv")

# 2. Convert Date
df["Date"] = pd.to_datetime(df["Date"])

# 3. Sort chronologically
df = df.sort_values("Date")

# 4. Set Date as index
df = df.set_index("Date")

# 5. Create complete daily date index
daily_index = pd.date_range(
    start=df.index.min(),
    end=df.index.max(),
    freq="D"
)

df = df.reindex(daily_index)
df.index.name = "Date"

# 6. Calculate rolling averages
df["7 Day Average"] = (
    df["Total System Load"].rolling(
        window=7,
        min_periods=1
    ).mean()
)

df["14 Day Average"] = (
    df["Total System Load"].rolling(
        window=14,
        min_periods=1
    ).mean()
)

# 7. Weekly analysis
weekly = df["Total System Load"].resample("W").mean()

# 8. Monthly analysis
monthly = df["Total System Load"].resample("ME").mean()

# 9. Display results
print("\nWEEKLY CARE LOAD")
print(weekly.head(10))

print("\nMONTHLY CARE LOAD")
print(monthly)

print("\nHIGHEST REPORTED CARE LOAD")
print(df["Total System Load"].max())

# 10. Plot daily care load
plt.figure(figsize=(14, 6))

plt.plot(
    df.index,
    df["Total System Load"],
    label="Daily System Load",
    alpha=0.5
)

plt.plot(
    df.index,
    df["7 Day Average"],
    label="7-Day Rolling Average"
)

plt.plot(
    df.index,
    df["14 Day Average"],
    label="14-Day Rolling Average"
)

plt.title("UAC Healthcare System Load Over Time")
plt.xlabel("Date")
plt.ylabel("Total System Load")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# 11. Save time-series dataset
df.to_csv("data/uac_time_series_analysis.csv")

print("\nTime-series analysis completed!")

print("\nMISSING DAILY RECORDS:")
print(df["Total System Load"].isna().sum())

print("\nAVAILABLE DAILY RECORDS:")
print(df["Total System Load"].notna().sum())
