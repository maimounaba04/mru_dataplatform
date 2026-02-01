import os
import joblib
import pandas as pd
import numpy as np
from services.ml_service.train import fetch_asset_data, engineer_features, FEATURE_COLUMNS


def test_model(asset_code):
    """
    Tests accuracy by:
    1. Loading the trained model
    2. Holding out the LAST 30 days (never seen during training)
    3. Predicting those 30 days
    4. Comparing predicted vs actual
    """
    model_path = f'models/{asset_code}_model.joblib'

    if not os.path.exists(model_path):
        print(f"❌ No model found for {asset_code}")
        return

    model = joblib.load(model_path)

    # Fetch all data
    df = fetch_asset_data(asset_code)
    df = engineer_features(df)
    df = df.dropna(subset=FEATURE_COLUMNS + ['value_mru'])

    if len(df) < 60:
        print(f"❌ Not enough data for {asset_code}")
        return

    # Split: everything except last 30 days = train, last 30 = test
    test_df = df.iloc[-30:].copy()
    X_test = test_df[FEATURE_COLUMNS]
    y_actual = test_df['value_mru'].values

    # Predict
    y_pred = model.predict(X_test)

    # Calculate metrics
    mae = np.mean(np.abs(y_actual - y_pred))
    rmse = np.sqrt(np.mean((y_actual - y_pred) ** 2))
    mean_price = np.mean(y_actual)
    mae_pct = (mae / mean_price) * 100       # How far off in %
    r2 = 1 - np.sum((y_actual - y_pred)**2) / np.sum((y_actual - np.mean(y_actual))**2)

    # Print results
    print(f"\n{'='*55}")
    print(f"  📊 {asset_code} — Last 30 Days Accuracy Test")
    print(f"{'='*55}")
    print(f"  R² Score:       {r2:.4f}   {'✅ Great' if r2 > 0.8 else '⚠️  OK' if r2 > 0.5 else '❌ Poor'}")
    print(f"  MAE:            {mae:.4f} MRU")
    print(f"  MAE %:          {mae_pct:.2f}%  {'✅ Great' if mae_pct < 2 else '⚠️  OK' if mae_pct < 5 else '❌ Poor'}")
    print(f"  RMSE:           {rmse:.4f} MRU")
    print(f"  Avg Price:      {mean_price:.4f} MRU")
    print(f"{'─'*55}")

    # Show day-by-day comparison
    print(f"\n  {'Day':<5} {'Date':<14} {'Actual':>12} {'Predicted':>12} {'Diff':>10}")
    print(f"  {'─'*55}")
    for i in range(len(y_actual)):
        diff = y_pred[i] - y_actual[i]
        sign = "+" if diff > 0 else ""
        date = test_df.iloc[i]['date'].strftime('%Y-%m-%d')
        print(f"  {i+1:<5} {date:<14} {y_actual[i]:>12.4f} {y_pred[i]:>12.4f} {sign}{diff:>9.4f}")

    print()


if __name__ == "__main__":
    # Test all saved models
    models_dir = 'models'
    if not os.path.exists(models_dir):
        print("❌ No models/ folder found. Run train_model.py first!")
        exit()

    model_files = [f.replace('_model.joblib', '') for f in os.listdir(models_dir) if f.endswith('_model.joblib')]

    if not model_files:
        print("❌ No trained models found. Run train_model.py first!")
        exit()

    print(f"🧪 Testing {len(model_files)} models: {model_files}\n")

    for code in model_files:
        test_model(code)