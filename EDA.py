
import pandas as pd

# Load cleaned dataset
df = pd.read_csv("Data/cleaned_uac_data.csv")

# Basic dataset information
print("Dataset Shape:", df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

# Statistical summary
print("\nStatistical Summary:")
print(df.describe())

# Missing values
print("\nMissing Values:")
print(df.isnull().sum())

# Date range
df["Date"] = pd.to_datetime(df["Date"])

print("\nStart Date:", df["Date"].min())
print("End Date:", df["Date"].max())

#visualization

import matplotlib.pyplot as plt

# CBP and HHS care trends
plt.figure(figsize=(12, 6))

plt.plot(
    df["Date"],
    df["Children in CBP custody"],
    label="CBP Custody"
)

plt.plot(
    df["Date"],
    df["Children in HHS Care"],
    label="HHS Care"
)

plt.title("CBP Custody vs HHS Care Over Time")
plt.xlabel("Date")
plt.ylabel("Number of Children")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.show()

