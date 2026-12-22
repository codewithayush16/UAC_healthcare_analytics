
import pandas as pd

# 1. Load original dataset
df=pd.read_csv("Data/HHS_Unaccompanied_Alien_Children_Program.csv")

print("Original dataset:", df.shape)

# 2. Remove completely empty rows
df = df.dropna(how="all")

# 3. Convert Date into datetime format
df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

# 4. Convert HHS Care into numeric format
df["Children in HHS Care"] = pd.to_numeric(
    df["Children in HHS Care"].astype(str).str.replace(",", ""),
    errors="coerce"
)

# 5. Sort dates chronologically
df = df.sort_values("Date")

# 6. Check duplicate dates
print("Duplicate dates:", df["Date"].duplicated().sum())

# 7. Display dataset information
print("\nDataset Information:")
print(df.info())

print("\nFirst five records:")
print(df.head())

print("\nLast five records:")
print(df.tail())

# 8. Save cleaned dataset
df.to_csv("data/cleaned_uac_data.csv", index=False)

print("\nCleaned dataset saved successfully!")
