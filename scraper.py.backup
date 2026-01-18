import os
import time
import requests
import yfinance as yf
import pandas as pd
import psycopg2
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_db_connection():
    return psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )

def fetch_bcm_rates():
    # Using the exact URL and date range you found
    url = "https://connect.bcm.mr/api/cours_change_reference?from=2024-01-01&to=2026-01-11&currency=*"
    try:
        logger.info("Fetching data from BCM API...")
        response = requests.get(url, timeout=20, verify=False)
        data = response.json()
        
        rates_lookup = {}
        for entry in data:
            # Match your JSON keys: 'currency' and 'date'
            if entry.get('currency') == 'USD':
                date_str = entry['date']
                # Calculate real rate: Value divided by Weight
                weight = float(entry.get('weight', 1))
                value = float(entry.get('value'))
                rates_lookup[date_str] = value / weight
        
        return rates_lookup
    except Exception as e:
        logger.error(f"BCM API Error: {e}")
        return {}

def save_data(asset_code, name, category, dataframe, mru_rates):
    conn = get_db_connection()
    cur = conn.cursor()
    
    # 1. Get or Create Asset
    cur.execute("SELECT id FROM app_asset WHERE code = %s", (asset_code,))
    res = cur.fetchone()
    if res:
        asset_id = res[0]
    else:
        cur.execute("INSERT INTO app_asset (code, name, category) VALUES (%s, %s, %s) RETURNING id",
                    (asset_code, name, category))
        asset_id = cur.fetchone()[0]

    # 2. Save Prices (Idempotent)
    # 2. Save Prices (Idempotent)
    for date, row in dataframe.iterrows():
        date_str = str(date.date())
        raw_val = float(row.iloc[0] if isinstance(row, pd.Series) else row['Close'])
        
        rate = mru_rates.get(date_str, 39.8) 
        
        # Determine the final value based on the asset type
        if asset_code == 'EUR':
            # Convert EUR/USD cross-rate to EUR/MRU
            final_val = raw_val * rate if raw_val < 5 else raw_val
        
        elif asset_code == 'CNY':
            # Handle the BCM "Weight of 100" for Yuan
            final_val = raw_val / 100 if raw_val > 100 else raw_val
            
        elif asset_code == 'USD':
            # USD is our base reference from BCM
            final_val = raw_val
            
        else:
            # For Commodities (Gold, Iron) and Crypto (BTC)
            # They are in USD, so multiply by the daily MRU rate
            final_val = raw_val * rate
        
        cur.execute("""
            INSERT INTO app_price (date, value_mru, asset_id)
            VALUES (%s, %s, %s)
            ON CONFLICT (asset_id, date) DO NOTHING
        """, (date.date(), final_val, asset_id))
    conn.commit()
    cur.close()
    conn.close()
    logger.info(f"Successfully synced {asset_code}")

if __name__ == "__main__":
    # Pull the historical lookup table first
    mru_history = fetch_bcm_rates()
    
    # Define assets to track
    # Note: For USD/EUR we use BCM directly, for BTC/GOLD we use Yahoo + BCM conversion
    assets = [
    {"code": "BTC", "name": "Bitcoin", "cat": "currency", "ticker": "BTC-USD", "convert": True},
    {"code": "ETH", "name": "Ethereum", "cat": "currency", "ticker": "ETH-USD", "convert": True}, # Optional bonus
    {"code": "EUR", "name": "Euro", "cat": "currency", "ticker": "EURUSD=X", "convert": True},
    {"code": "CNY", "name": "Chinese Yuan", "cat": "currency", "ticker": "CNY=X", "convert": True},
    {"code": "USD", "name": "US Dollar", "cat": "currency", "ticker": "USD", "convert": False},
    {"code": "GOLD", "name": "Gold", "cat": "commodity", "ticker": "GC=F", "convert": True},
    {"code": "IRON", "name": "Iron Ore", "cat": "commodity", "ticker": "TIO=F", "convert": True},
    {"code": "COPPER", "name": "Copper", "cat": "commodity", "ticker": "HG=F", "convert": True},
]

    for a in assets:
        if a['code'] == "USD":
            # For USD itself, create data directly from the BCM rates dictionary
            df = pd.DataFrame([{'Close': v} for v in mru_history.values()], 
                              index=[pd.to_datetime(d) for d in mru_history.keys()], columns=['Close'])
            save_data(a['code'], a['name'], a['cat'], df, mru_history)
        else:
            logger.info(f"Downloading {a['ticker']} history...")
            df = yf.download(a['ticker'], period="2y", interval="1d")
            save_data(a['code'], a['name'], a['cat'], df, mru_history)