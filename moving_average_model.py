
import pandas as pd
import numpy as np

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error
)

# Load monthly dataset
df = pd.read_csv("data/monthly_data.csv")

df["Date"] = pd.to_datetime(df["Date"])
df = df.set_index("Date").sort_index()

series = df["mean"]

# Split into training and testing
split = int(len(series) * 0.8)

train = series.iloc[:split]
test = series.iloc[split:]

# Calculate average of last 3 training months
moving_average = train.tail(3).mean()

# Predict test months using that average
predictions = pd.Series(
    moving_average,
    index=test.index
)

# Calculate accuracy
mae = mean_absolute_error(test, predictions)

rmse = np.sqrt(
    mean_squared_error(test, predictions)
)

print("\nMOVING AVERAGE MODEL")
print("MAE:", mae)
print("RMSE:", rmse)

print("\nMODEL COMPARISON")
print("Holt MAE: 855.14")
print("Baseline MAE: 147.74")
print("Moving Average MAE:", mae)
