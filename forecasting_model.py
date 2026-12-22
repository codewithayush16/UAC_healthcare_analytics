
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_squared_error

# 1. Load monthly data
df = pd.read_csv("data/monthly_data.csv")

# 2. Convert date
df["Date"] = pd.to_datetime(df["Date"])

# 3. Set date as index
df = df.set_index("Date").sort_index()

# 4. Select monthly average system load
series = df["mean"]

# 5. Check data quality
if series.isna().any():
    raise ValueError("Missing monthly values found.")

if len(series) < 18:
    raise ValueError("Not enough monthly observations.")

# 6. Split data into training and testing
split = int(len(series) * 0.8)

train = series.iloc[:split]
test = series.iloc[split:]

# 7. Train Holt's Linear Trend model
model = ExponentialSmoothing(
    train,
    trend="add",
    seasonal=None,
    initialization_method="estimated"
)

fitted_model = model.fit()

# 8. Predict test data
predictions = fitted_model.forecast(len(test))

# 9. Evaluate accuracy
mae = mean_absolute_error(test, predictions)

rmse = np.sqrt(
    mean_squared_error(test, predictions)
)

print("\nMODEL ACCURACY")
print("MAE:", mae)
print("RMSE:", rmse)


# Baseline: predict every test month using
# the last observed training value

baseline_predictions = pd.Series(
    train.iloc[-1],
    index=test.index
)

baseline_mae = mean_absolute_error(
    test,
    baseline_predictions
)

baseline_rmse = np.sqrt(
    mean_squared_error(
        test,
        baseline_predictions
    )
)

print("\nBASELINE MODEL ACCURACY")
print("Baseline MAE:", baseline_mae)
print("Baseline RMSE:", baseline_rmse)

print("\nMODEL COMPARISON")

if mae < baseline_mae:
    print("Holt's model has lower MAE than baseline.")
else:
    print("Baseline has lower MAE than Holt's model.")


# 10. Train final model on all available data
final_model = ExponentialSmoothing(
    series,
    trend="add",
    seasonal=None,
    initialization_method="estimated"
).fit()

# 11. Forecast next three months
future_forecast = final_model.forecast(3)

print("\nNEXT THREE MONTHS FORECAST")
print(future_forecast)

# 12. Plot actual vs predicted
plt.figure(figsize=(12, 6))

plt.plot(train.index, train, label="Training Data")
plt.plot(test.index, test, label="Actual Test Data")
plt.plot(
    predictions.index,
    predictions,
    label="Predicted Test Data"
)

plt.title("UAC Healthcare System Load Forecast")
plt.xlabel("Month")
plt.ylabel("Average System Load")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# 13. Save future predictions
future_forecast.to_csv(
    "data/uac_future_forecast.csv",
    header=["Forecasted System Load"]
)

print("\nForecasting completed successfully!")
