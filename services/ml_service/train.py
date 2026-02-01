import os
import psycopg2
import pandas as pd
import numpy as np
import joblib
import warnings
from datetime import datetime, timedelta
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.model_selection import train_test_split, TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.pipeline import Pipeline

warnings.filterwarnings('ignore')


# ─────────────────────────────────────────────
# 1. DATABASE CONNECTION (safe, parameterized)
# ─────────────────────────────────────────────
def get_connection():
    return psycopg2.connect(
        dbname=os.getenv('DB_NAME', 'currency_db'),
        user=os.getenv('DB_USER', 'postgres'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST', 'db')
    )


def fetch_asset_data(asset_code):
    """Fetch data using parameterized query — no SQL injection"""
    conn = get_connection()
    query = """
        SELECT p.date, p.value_mru
        FROM app_price p
        JOIN app_asset a ON p.asset_id = a.id
        WHERE a.code = %s
        ORDER BY p.date ASC
    """
    df = pd.read_sql(query, conn, params=(asset_code,))
    conn.close()
    df['date'] = pd.to_datetime(df['date'])
    df['value_mru'] = df['value_mru'].astype(float)
    return df


# ─────────────────────────────────────────────
# 2. FEATURE ENGINEERING (the real improvement)
# ─────────────────────────────────────────────
def engineer_features(df):
    """
    Create meaningful features from raw date + price data.
    More features = model understands patterns much better.
    """
    df = df.sort_values('date').reset_index(drop=True)

    # ── Time-based features ──
    df['day_of_week'] = df['date'].dt.dayofweek          # 0=Mon, 6=Sun
    df['day_of_month'] = df['date'].dt.day
    df['month'] = df['date'].dt.month
    df['quarter'] = df['date'].dt.quarter
    df['is_month_start'] = df['date'].dt.is_month_start.astype(int)
    df['is_month_end'] = df['date'].dt.is_month_end.astype(int)
    df['days_since_start'] = (df['date'] - df['date'].min()).dt.days  # Trend

    # ── Lag features (previous prices) ──
    df['lag_1'] = df['value_mru'].shift(1)               # Yesterday
    df['lag_3'] = df['value_mru'].shift(3)               # 3 days ago
    df['lag_7'] = df['value_mru'].shift(7)               # 1 week ago
    df['lag_30'] = df['value_mru'].shift(30)             # 1 month ago

    # ── Rolling averages (moving averages) ──
    df['ma_7'] = df['value_mru'].shift(1).rolling(window=7, min_periods=1).mean()
    df['ma_30'] = df['value_mru'].shift(1).rolling(window=30, min_periods=1).mean()
    df['ma_90'] = df['value_mru'].shift(1).rolling(window=90, min_periods=1).mean()

    # ── Rolling standard deviation (volatility) ──
    df['vol_7'] = df['value_mru'].shift(1).rolling(window=7, min_periods=1).std()
    df['vol_30'] = df['value_mru'].shift(1).rolling(window=30, min_periods=1).std()

    # ── Momentum / Rate of change ──
    df['momentum_7'] = df['value_mru'].shift(1) - df['value_mru'].shift(7)
    df['momentum_30'] = df['value_mru'].shift(1) - df['value_mru'].shift(30)
    df['pct_change_1'] = df['value_mru'].shift(1).pct_change()
    df['pct_change_7'] = df['value_mru'].shift(1).pct_change(7)

    # ── Distance from moving averages ──
    df['dist_ma_7'] = df['value_mru'].shift(1) - df['ma_7']
    df['dist_ma_30'] = df['value_mru'].shift(1) - df['ma_30']

    # ── Exponential moving averages (EMA) ──
    df['ema_7'] = df['value_mru'].shift(1).ewm(span=7, adjust=False).mean()
    df['ema_30'] = df['value_mru'].shift(1).ewm(span=30, adjust=False).mean()

    # ── Min/Max over rolling windows ──
    df['min_30'] = df['value_mru'].shift(1).rolling(window=30, min_periods=1).min()
    df['max_30'] = df['value_mru'].shift(1).rolling(window=30, min_periods=1).max()
    df['range_30'] = df['max_30'] - df['min_30']

    return df


# ─────────────────────────────────────────────
# 3. MODEL TRAINING WITH EVALUATION
# ─────────────────────────────────────────────
FEATURE_COLUMNS = [
    'days_since_start', 'day_of_week', 'day_of_month', 'month', 'quarter',
    'is_month_start', 'is_month_end',
    'lag_1', 'lag_3', 'lag_7', 'lag_30',
    'ma_7', 'ma_30', 'ma_90',
    'vol_7', 'vol_30',
    'momentum_7', 'momentum_30',
    'pct_change_1', 'pct_change_7',
    'dist_ma_7', 'dist_ma_30',
    'ema_7', 'ema_30',
    'min_30', 'max_30', 'range_30',
]


def train_asset_model(asset_code):
    print(f"\n{'='*50}")
    print(f"  Training model for: {asset_code}")
    print(f"{'='*50}")

    # 1. Fetch & engineer features
    df = fetch_asset_data(asset_code)
    if df.empty:
        print(f"  ❌ No data found for {asset_code}")
        return None

    print(f"  📊 Raw data points: {len(df)}")

    df = engineer_features(df)

    # 2. Drop rows with NaN (caused by lags/rolling on first rows)
    df = df.dropna(subset=FEATURE_COLUMNS + ['value_mru'])
    print(f"  📊 After feature engineering: {len(df)} usable rows")

    if len(df) < 60:
        print(f"  ❌ Not enough data for {asset_code} (need at least 60 rows)")
        return None

    X = df[FEATURE_COLUMNS]
    y = df['value_mru']

    # 3. Time-series split (no random shuffle — preserves chronological order)
    tscv = TimeSeriesSplit(n_splits=5)

    # 4. Train GradientBoosting (best for tabular time-series)
    model = Pipeline([
        ('scaler', StandardScaler()),
        ('gbr', GradientBoostingRegressor(
            n_estimators=300,
            max_depth=5,
            learning_rate=0.05,
            subsample=0.8,
            min_samples_leaf=10,
            random_state=42
        ))
    ])

    # 5. Cross-validation scores
    rmse_scores = []
    mae_scores = []
    r2_scores = []

    for train_idx, val_idx in tscv.split(X):
        X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
        y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

        model.fit(X_train, y_train)
        y_pred = model.predict(X_val)

        rmse_scores.append(np.sqrt(mean_squared_error(y_val, y_pred)))
        mae_scores.append(mean_absolute_error(y_val, y_pred))
        r2_scores.append(r2_score(y_val, y_pred))

    # 6. Train final model on ALL data
    model.fit(X, y)

    # 7. Print evaluation
    print(f"\n  📈 Model Evaluation (5-Fold Time Series CV):")
    print(f"     RMSE:  {np.mean(rmse_scores):.4f} ± {np.std(rmse_scores):.4f}")
    print(f"     MAE:   {np.mean(mae_scores):.4f} ± {np.std(mae_scores):.4f}")
    print(f"     R²:    {np.mean(r2_scores):.4f} ± {np.std(r2_scores):.4f}")

    # 8. Feature importance
    importances = model.named_steps['gbr'].feature_importances_
    feat_imp = pd.Series(importances, index=FEATURE_COLUMNS).sort_values(ascending=False)
    print(f"\n  🔍 Top 5 Most Important Features:")
    for feat, imp in feat_imp.head(5).items():
        print(f"     {feat:20s} → {imp:.4f}")

    # 9. Save model + metadata
    os.makedirs('models', exist_ok=True)
    model_path = f'models/{asset_code}_model.joblib'
    joblib.dump(model, model_path)

    metadata = {
        'asset_code': asset_code,
        'trained_at': datetime.now().isoformat(),
        'n_samples': int(len(df)),
        'features': FEATURE_COLUMNS,
        'rmse': float(np.mean(rmse_scores)),
        'mae': float(np.mean(mae_scores)),
        'r2': float(np.mean(r2_scores)),
        'feature_importances': {k: float(v) for k, v in feat_imp.to_dict().items()},
        'last_known_date': df['date'].max().strftime('%Y-%m-%d'),
        'last_known_price': float(df['value_mru'].iloc[-1]),
    }
    joblib.dump(metadata, f'models/{asset_code}_metadata.joblib')

    print(f"\n  ✅ Model saved → {model_path}")
    return metadata


# ─────────────────────────────────────────────
# 4. PREDICTION FUNCTION
# ─────────────────────────────────────────────
def predict_future(asset_code, days_ahead=30):
    model_path = f'models/{asset_code}_model.joblib'
    if not os.path.exists(model_path):
        return None

    model = joblib.load(model_path)
    
    # 1. Fetch ALL data to have enough history for lags/MA
    df_base = fetch_asset_data(asset_code)
    
    predictions = []
    
    # We loop day-by-day to "re-calculate" features for each new prediction
    for i in range(1, days_ahead + 1):
        # 2. Add a 'placeholder' row for the future date
        last_date = df_base['date'].max()
        future_date = last_date + timedelta(days=1)
        
        # Create a temporary row with NaN price
        future_row = pd.DataFrame({'date': [future_date], 'value_mru': [np.nan]})
        df_temp = pd.concat([df_base, future_row], ignore_index=True)
        
        # 3. Calculate features including the new date
        df_feat = engineer_features(df_temp)
        
        # 4. Grab ONLY the last row (the one we want to predict)
        # IMPORTANT: Do NOT use dropna() here on the whole dataframe
        X_future = df_feat.tail(1)[FEATURE_COLUMNS]
        
        # 5. Predict
        pred_val = model.predict(X_future)[0]
        
        predictions.append({
            'date': future_date.strftime('%Y-%m-%d'),
            'predicted_price': round(float(pred_val), 4)
        })
        
        # 6. Update the 'base' dataframe so the NEXT iteration has a real lag_1
        new_real_row = pd.DataFrame({'date': [future_date], 'value_mru': [pred_val]})
        df_base = pd.concat([df_base, new_real_row], ignore_index=True)

    return pd.DataFrame(predictions)
# ─────────────────────────────────────────────
# 5. MAIN — Train all assets
# ─────────────────────────────────────────────
if __name__ == "__main__":
    # Fetch all asset codes dynamically from DB
    conn = get_connection()
    assets_df = pd.read_sql("SELECT code FROM app_asset", conn)
    conn.close()
    asset_codes = assets_df['code'].tolist()

    print(f"🚀 Training models for {len(asset_codes)} assets: {asset_codes}\n")

    results = {}
    for code in asset_codes:
        meta = train_asset_model(code)
        if meta:
            results[code] = meta

    # Summary
    print(f"\n{'='*50}")
    print(f"  📊 TRAINING SUMMARY")
    print(f"{'='*50}")
    print(f"  {'Asset':<8} {'R²':>8} {'RMSE':>12} {'MAE':>12} {'Samples':>10}")
    print(f"  {'-'*54}")
    for code, meta in results.items():
        print(f"  {code:<8} {meta['r2']:>8.4f} {meta['rmse']:>12.4f} {meta['mae']:>12.4f} {meta['n_samples']:>10}")

    # Demo predictions
    print(f"\n\n{'='*50}")
    print(f"  🔮 PREDICTIONS DEMO (next 7 days)")
    print(f"{'='*50}")
    for code in list(results.keys())[:3]:
        predict_future(code, days_ahead=7)