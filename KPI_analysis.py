
import pandas as pd
import numpy as np

# 1. Load cleaned dataset
df = pd.read_csv("data/cleaned_uac_data.csv")

# 2. Convert dates
df["Date"] = pd.to_datetime(df["Date"])

# 3. Convert numeric columns
numeric_columns = [
    "Children in CBP custody",
    "Children transferred out of CBP custody",
    "Children in HHS Care",
    "Children discharged from HHS Care"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col].astype(str).str.replace(",", ""),
        errors="coerce"
    )

# 4. Sort dates
df = df.sort_values("Date").reset_index(drop=True)

# 5. Calculate Total System Load
df["Total System Load"] = (
    df["Children in CBP custody"] +
    df["Children in HHS Care"]
)

# 6. Calculate Net Daily Intake
df["Net Daily Intake"] = (
    df["Children transferred out of CBP custody"] -
    df["Children discharged from HHS Care"]
)

# 7. Calculate Care Load Growth Rate
df["Care Load Growth Rate"] = (
    df["Total System Load"].pct_change() * 100
)

# 8. Calculate Backlog Indicator
df["Backlog Indicator"] = (
    df["Net Daily Intake"].cumsum()
)

# 9. Calculate Discharge Offset Ratio
df["Discharge Offset Ratio"] = np.where(
    df["Children transferred out of CBP custody"] > 0,
    (
        df["Children discharged from HHS Care"] /
        df["Children transferred out of CBP custody"]
    ) * 100,
    np.nan
)

# 10. Display results
print("\nKPI ANALYSIS")
print(df[[
    "Date",
    "Total System Load",
    "Net Daily Intake",
    "Care Load Growth Rate",
    "Backlog Indicator",
    "Discharge Offset Ratio"
]].head(10))

# 11. KPI Summary
print("\nOVERALL KPI SUMMARY")

print("Average System Load:",
      df["Total System Load"].mean())

print("Maximum System Load:",
      df["Total System Load"].max())

print("Average Net Intake:",
      df["Net Daily Intake"].mean())

print("Average Discharge Offset Ratio:",
      df["Discharge Offset Ratio"].mean())

# 12. Save KPI dataset
df.to_csv("data/uac_kpi_analysis.csv", index=False)

print("\nKPI analysis completed successfully!")
