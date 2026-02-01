import os
import requests
import yfinance as yf
import pandas as pd
import psycopg2
import logging
from datetime import datetime, date
from prefect import flow, task

# Structured Logging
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

@task(retries=3, retry_delay_seconds=60, name="Fetch BCM Rates")
def fetch_bcm_rates():
    today = date.today().strftime('%Y-%m-%d')
    url = f"https://connect.bcm.mr/api/cours_change_reference?from=2024-01-01&to={today}&currency=*"
    try:
        logger.info("Connecting to BCM API for official rates...")
        response = requests.get(url, timeout=25, verify=False)
        response.raise_for_status()
        data = response.json()
        
        rates_lookup = {}
        for entry in data:
            if entry.get('currency') == 'USD':
                # Exact logic: value divided by weight
                rates_lookup[entry['date']] = float(entry.get('value')) / float(entry.get('weight', 1))
        
        return rates_lookup
    except Exception as e:
        logger.error(f"BCM API Error: {e}")
        return {}

@task(name="Process and Save Asset")
def save_data(asset_code, name, category, dataframe, mru_rates):
    """Uses your original Asset check logic to avoid 'ON CONFLICT' issues on Asset table"""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # --- YOUR ORIGINAL ASSET CHECK LOGIC ---
    cur.execute("SELECT id FROM app_asset WHERE code = %s", (asset_code,))
    res = cur.fetchone()
    if res:
        asset_id = res[0]
    else:
        cur.execute(
            "INSERT INTO app_asset (code, name, category) VALUES (%s, %s, %s) RETURNING id",
            (asset_code, name, category)
        )
        asset_id = cur.fetchone()[0]

    count = 0
    for date_idx, row in dataframe.iterrows():
        date_str = str(date_idx.date())
        raw_val = float(row.iloc[0] if isinstance(row, pd.Series) else row['Close'])
        
        # Get daily MRU rate or fallback
        rate = mru_rates.get(date_str, 39.75) 
        
        # --- YOUR ORIGINAL TRANSFORMATION LOGIC ---
        if asset_code == 'EUR':
            # Convert EUR/USD cross-rate from Yahoo to EUR/MRU
            final_val = raw_val * rate if raw_val < 5 else raw_val
        elif asset_code == 'CNY':
            final_val = raw_val / 100 if raw_val > 100 else raw_val
        elif asset_code == 'USD':
            final_val = raw_val
        else:
            # BTC, Gold, Iron, Copper are USD-based commodities
            final_val = raw_val * rate

        data_source = "BCM" if asset_code == "USD" else "Yahoo Finance"
        
        # SQL Insert with UPDATE on conflict for the Prices (to keep data fresh)
        cur.execute("""
            INSERT INTO app_price (date, value_mru, asset_id, source)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (asset_id, date) 
            DO UPDATE SET value_mru = EXCLUDED.value_mru
        """, (date_idx.date(), final_val, asset_id, data_source))
        count += 1
    
    conn.commit()
    cur.close()
    conn.close()
    logger.info(f"Successfully synced {asset_code}: {count} records.")
    return count

@flow(name="MRU Data Acquisition Pipeline")
def scraper_flow():
    mru_history = fetch_bcm_rates()
    
    assets_to_sync = [
        {"code": "BTC", "name": "Bitcoin", "cat": "currency", "ticker": "BTC-USD"},
        {"code": "EUR", "name": "Euro", "cat": "currency", "ticker": "EURUSD=X"},
        {"code": "CNY", "name": "Chinese Yuan", "cat": "currency", "ticker": "CNY=X"},
        {"code": "GOLD", "name": "Gold", "cat": "commodity", "ticker": "GC=F"},
        {"code": "IRON", "name": "Iron Ore", "cat": "commodity", "ticker": "TIO=F"},
        {"code": "COPPER", "name": "Copper", "cat": "commodity", "ticker": "HG=F"},
        {"code": "USD", "name": "US Dollar", "cat": "currency", "ticker": "USD"},
    ]

    for a in assets_to_sync:
        if a['code'] == "USD":
            # Generate USD history directly from cached BCM rates
            df = pd.DataFrame(
                [{'Close': v} for v in mru_history.values()], 
                index=[pd.to_datetime(d) for d in mru_history.keys()], 
                columns=['Close']
            )
            save_data(a['code'], a['name'], a['cat'], df, mru_history)
        else:
            logger.info(f"Downloading 2-year history for {a['ticker']}...")
            df = yf.download(a['ticker'], period="2y", interval="1d")
            save_data(a['code'], a['name'], a['cat'], df, mru_history)

if __name__ == "__main__":
    scraper_flow()