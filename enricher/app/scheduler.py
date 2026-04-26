from apscheduler.schedulers.blocking import BlockingScheduler
from enricher.app.enricher import OrganizationEnricher
from shared.database import get_sync_db
from pymongo import MongoClient
import logging
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def test_connection() -> bool:
    try:
        MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://mongo:27017")
        client = MongoClient(MONGODB_URL)
        client.admin.command("ping")
        logger.info("Successfully connected to MongoDB")
        return True
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        return False


def run_enricher():
    db = get_sync_db()
    enricher = OrganizationEnricher(db)
    enricher.process_all_pending()


def main():
    logger.info("Starting enricher scheduler...")

    if not test_connection():
        logger.error("Cannot start scheduler - no database connection")
        return

    scheduler = BlockingScheduler()

    # Запуск каждый день в 03:00
    scheduler.add_job(run_enricher, "cron", hour=3, minute=0, id="enricher_job")

    logger.info("Scheduler configured to run daily at 3 AM. Running initial enrichment...")
    run_enricher()

    logger.info("Starting scheduler loop...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


if __name__ == "__main__":
    main()
