import os
import requests
import yfinance as yf
import pandas as pd
import psycopg2
import logging
from datetime import datetime

# 1. SID31 Requirement: Structured Logging [cite: 10, 53]
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def get_db_connection():
    """Establishes connection to PostgreSQL as defined in SID32[cite: 12, 46]."""
    return psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )

def fetch_bcm_rates():

    from datetime import date
    today = date.today().strftime('%Y-%m-%d')
    """Retrieves 24+ months of official USD/MRU rates from BCM API[cite: 5, 71]."""
    url = f"https://connect.bcm.mr/api/cours_change_reference?from=2024-01-01&to={today}&currency=*"
    try:
        logger.info("Connecting to BCM API for historical reference rates...")
        # verify=False is used due to local issuer certificate issues on dlab server
        response = requests.get(url, timeout=25, verify=False)
        response.raise_for_status()
        data = response.json()
        
        rates_lookup = {}
        for entry in data:
            if entry.get('currency') == 'USD':
                date_str = entry['date']
                weight = float(entry.get('weight', 1))
                value = float(entry.get('value'))
                rates_lookup[date_str] = value / weight
        
        logger.info(f"Successfully cached {len(rates_lookup)} days of BCM rates.")
        return rates_lookup
    except Exception as e:
        logger.error(f"Critical BCM API Error: {e} [cite: 51]")
        return {}

def save_data(asset_code, name, category, dataframe, mru_rates):
    """Transforms and loads data into PostgreSQL with idempotence[cite: 56, 69]."""
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Ensure Asset exists in app_asset [cite: 68]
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

    # Process and save prices 
    count = 0
    for date, row in dataframe.iterrows():
        date_str = str(date.date())
        # Fix for FutureWarning in pandas
        raw_val = float(row.iloc[0] if isinstance(row, pd.Series) else row['Close'])
        
        # Get daily MRU rate or fallback to a reasonable average for 2024-2025
        rate = mru_rates.get(date_str, 39.75) 
        
        # Transformation Logic based on asset type [cite: 5, 6]
        if asset_code == 'EUR':
            # Convert EUR/USD cross-rate from Yahoo to EUR/MRU
            final_val = raw_val * rate if raw_val < 5 else raw_val
        elif asset_code == 'CNY':
            # Handle BCM weight of 100 for Yuan
            final_val = raw_val / 100 if raw_val > 100 else raw_val
        elif asset_code == 'USD':
            final_val = raw_val
        else:
            # BTC, Gold, Iron, Copper are USD-based commodities [cite: 6]
            final_val = raw_val * rate
        data_source = "BCM" if asset_code == "USD" else "Yahoo Finance"
        
        # SQL Insert with Idempotence (ON CONFLICT) [cite: 56, 79]
        # Update the SQL in your scraper.py:
        cur.execute("""
          INSERT INTO app_price (date, value_mru, asset_id, source)
          VALUES (%s, %s, %s, %s)
          ON CONFLICT (asset_id, date) 
          DO UPDATE SET value_mru = EXCLUDED.value_mru
          """, (date.date(), final_val, asset_id, data_source))

        count += 1
    
    conn.commit()
    cur.close()
    conn.close()
    logger.info(f"Successfully synced {asset_code}: {count} records processed.")

if __name__ == "__main__":
    mru_history = fetch_bcm_rates()
    
    # Mandatory assets from Section 1 & 2.1 [cite: 5, 6, 20, 21]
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
            # period="2y" ensures the 24-month requirement is met [cite: 7, 71]
            df = yf.download(a['ticker'], period="2y", interval="1d")
            save_data(a['code'], a['name'], a['cat'], df, mru_history)
