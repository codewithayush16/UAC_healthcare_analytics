
import pandas as pd

# Load the KPI dataset
df = pd.read_csv("data/uac_kpi_analysis.csv")

# Convert Date column
df["Date"] = pd.to_datetime(df["Date"])

# Arrange dates chronologically
df = df.sort_values("Date")
df = df.set_index("Date")

# Weekly data coverage
weekly = df["Total System Load"].resample("W").agg(
    ["mean", "count"]
)

# Monthly data coverage
monthly = df["Total System Load"].resample("ME").agg(
    ["mean", "count"]
)

print("\nWEEKLY DATA COVERAGE")
print(weekly.head(15))

print("\nMONTHLY DATA COVERAGE")
print(monthly)

print("\nDATA QUALITY CHECK")
print("Weeks with no records:", (weekly["count"] == 0).sum())
print("Months with no records:", (monthly["count"] == 0).sum())

# Save results
weekly.to_csv("data/weekly_data.csv")
monthly.to_csv("data/monthly_data.csv")

print("\nForecasting readiness check completed!")
