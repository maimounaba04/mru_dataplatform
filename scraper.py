import os
import sys
import time
import logging
from datetime import datetime
import requests
import psycopg2
from decimal import Decimal

# Logging structuré
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

class CurrencyScraper:
    def __init__(self):
        self.max_retries = int(os.getenv('MAX_RETRIES', 3))
        self.db_config = {
            'host': os.getenv('DB_HOST', 'db'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': os.getenv('DB_NAME', 'currency_db'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD')
        }
        logger.info("CurrencyScraper initialized")
    
    def fetch_with_retry(self, url):
        """Fetch avec gestion d'erreurs et retries"""
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"Fetching {url} (attempt {attempt}/{self.max_retries})")
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                logger.info("Successfully fetched data")
                return response.json()
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout on attempt {attempt}")
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error: {e}")
            
            if attempt < self.max_retries:
                wait = 2 ** attempt
                logger.info(f"Waiting {wait}s before retry...")
                time.sleep(wait)
        
        logger.error(f"Failed after {self.max_retries} attempts")
        return None
    
    def connect_db(self):
        """Connexion PostgreSQL"""
        try:
            conn = psycopg2.connect(**self.db_config)
            logger.info("Connected to PostgreSQL")
            return conn
        except Exception as e:
            logger.error(f"DB connection failed: {e}")
            raise
    
    def save_price(self, conn, asset_code, price_mru, source):
        """Sauvegarder avec upsert (évite doublons)"""
        try:
            with conn.cursor() as cursor:
                query = """
                    INSERT INTO app_price (asset_id, date, price_mru, source, created_at, updated_at)
                    VALUES (
                        (SELECT id FROM app_asset WHERE code = %s),
                        %s, %s, %s, NOW(), NOW()
                    )
                    ON CONFLICT (asset_id, date) 
                    DO UPDATE SET 
                        price_mru = EXCLUDED.price_mru,
                        updated_at = NOW()
                """
                cursor.execute(query, (
                    asset_code,
                    datetime.now().date(),
                    price_mru,
                    source
                ))
                conn.commit()
                logger.info(f"Saved {asset_code}: {price_mru} MRU")
                return True
        except Exception as e:
            logger.error(f"Error saving {asset_code}: {e}")
            conn.rollback()
            return False
    
    def scrape(self):
        """Scraping principal"""
        logger.info("=" * 60)
        logger.info("Starting scraping job")
        logger.info("=" * 60)
        
        try:
            # Exemple: API Exchange Rate
            data = self.fetch_with_retry('https://api.exchangerate-api.com/v4/latest/MRU')
            
            if not data:
                logger.error("No data fetched")
                return 0
            
            conn = self.connect_db()
            saved = 0
            
            currencies = ['USD', 'EUR', 'CNY']
            for currency in currencies:
                if currency in data.get('rates', {}):
                    rate = data['rates'][currency]
                    price_mru = 1 / rate if rate > 0 else 0
                    
                    if self.save_price(conn, currency, price_mru, 'exchangerate-api.com'):
                        saved += 1
            
            conn.close()
            logger.info(f"Scraping completed: {saved} prices saved")
            return saved
            
        except Exception as e:
            logger.error(f"Scraping failed: {e}", exc_info=True)
            return 0

def main():
    logger.info("Scraper Service started")
    interval = int(os.getenv('SCRAPER_INTERVAL', 86400))
    scraper = CurrencyScraper()
    
    time.sleep(20)  # Attendre PostgreSQL
    
    while True:
        try:
            scraper.scrape()
        except Exception as e:
            logger.error(f"Cycle failed: {e}")
        
        logger.info(f"Next scrape in {interval}s ({interval/3600:.1f}h)")
        time.sleep(interval)

if __name__ == "__main__":
    main()
