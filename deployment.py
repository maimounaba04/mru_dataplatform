import os
from scraper import scraper_flow
from prefect import flow

if __name__ == "__main__":
    # We use from_source to tell Prefect the code is local
    scraper_flow.from_source(
        source="/code", 
        entrypoint="scraper.py:scraper_flow"
    ).deploy(
        name="Daily MRU Data Sync",
        work_pool_name="default-agent-pool",
        cron="0 0 * * *",
    )
    print("✅ Success! Deployment registered using local source.")