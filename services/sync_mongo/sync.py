import os
import sys
import time
import logging
from datetime import datetime
import psycopg2
from pymongo import MongoClient
from psycopg2.extras import RealDictCursor

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class PostgresMongoSync:
    def __init__(self):
        # Configuration PostgreSQL
        self.pg_config = {
            'host': os.getenv('DB_HOST', 'db'),
            'port': os.getenv('DB_PORT', '5432'),
            'database': os.getenv('DB_NAME', 'currency_db'),
            'user': os.getenv('DB_USER', 'postgres'),
            'password': os.getenv('DB_PASSWORD')
        }
        
        # Configuration MongoDB
        mongo_url = os.getenv('MONGO_URL', 'mongodb://admin:admin@mongo:27017/')
        self.mongo_client = MongoClient(mongo_url)
        self.mongo_db = self.mongo_client['currency_db']
        self.prices_collection = self.mongo_db['prices']
        
        logger.info("PostgresMongoSync initialized")
    
    def connect_postgres(self):
        """Connexion à PostgreSQL"""
        try:
            conn = psycopg2.connect(**self.pg_config)
            logger.info("Connected to PostgreSQL")
            return conn
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {e}")
            raise
    
    def fetch_prices_from_postgres(self, conn):
        """Récupérer les données de PostgreSQL"""
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                # Requête pour récupérer tous les prix
                query = """
                    SELECT 
                        p.id,
                        a.code as asset_code,
                        a.name as asset_name,
                        a.category as asset_category,
                        p.date,
                        p.price_mru,
                        p.source,
                        p.created_at,
                        p.updated_at
                    FROM app_price p
                    JOIN app_asset a ON p.asset_id = a.id
                    ORDER BY p.date DESC, a.code
                """
                cursor.execute(query)
                prices = cursor.fetchall()
                
                logger.info(f"Fetched {len(prices)} price records from PostgreSQL")
                return prices
        except Exception as e:
            logger.error(f"Error fetching data from PostgreSQL: {e}")
            return []
    
    def sync_to_mongodb(self, prices):
        """Synchroniser vers MongoDB (dédoublonnage)"""
        if not prices:
            logger.warning("No prices to sync")
            return 0
        
        synced_count = 0
        error_count = 0
        
        for price in prices:
            try:
                # Créer un document MongoDB
                doc = {
                    'postgres_id': price['id'],
                    'asset_code': price['asset_code'],
                    'asset_name': price['asset_name'],
                    'asset_category': price['asset_category'],
                    'date': price['date'],
                    'price_mru': float(price['price_mru']),
                    'source': price['source'],
                    'synced_at': datetime.utcnow(),
                    'created_at': price['created_at'],
                    'updated_at': price['updated_at']
                }
                
                # Upsert (évite les doublons)
                self.prices_collection.update_one(
                    {'postgres_id': price['id']},
                    {'$set': doc},
                    upsert=True
                )
                
                synced_count += 1
                
                if synced_count % 100 == 0:
                    logger.info(f"Synced {synced_count} records...")
                    
            except Exception as e:
                error_count += 1
                logger.error(f"Error syncing record {price.get('id')}: {e}")
        
        logger.info(f"Sync completed: {synced_count} synced, {error_count} errors")
        return synced_count
    
    def run_sync(self):
        """Exécuter la synchronisation"""
        logger.info("=" * 50)
        logger.info("Starting PostgreSQL → MongoDB sync")
        logger.info("=" * 50)
        
        start_time = time.time()
        
        try:
            # Connexion PostgreSQL
            pg_conn = self.connect_postgres()
            
            # Récupérer les données
            prices = self.fetch_prices_from_postgres(pg_conn)
            
            # Synchroniser vers MongoDB
            synced_count = self.sync_to_mongodb(prices)
            
            # Fermer la connexion
            pg_conn.close()
            
            elapsed_time = time.time() - start_time
            logger.info(f"Sync finished in {elapsed_time:.2f}s")
            logger.info(f"Total records synced: {synced_count}")
            
            return synced_count
            
        except Exception as e:
            logger.error(f"Sync failed: {e}")
            return 0

def main():
    logger.info("PostgreSQL → MongoDB Sync Service started")
    
    # Intervalle (par défaut: 6h = 21600s)
    sync_interval = int(os.getenv('SYNC_INTERVAL', '21600'))
    
    syncer = PostgresMongoSync()
    
    # Attendre que les bases soient prêtes
    logger.info("Waiting for databases...")
    time.sleep(15)
    
    while True:
        try:
            syncer.run_sync()
        except Exception as e:
            logger.error(f"Sync cycle failed: {e}")
        
        logger.info(f"Next sync in {sync_interval}s ({sync_interval/3600:.1f}h)")
        time.sleep(sync_interval)

if __name__ == "__main__":
    main()
