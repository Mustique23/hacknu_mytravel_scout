from apscheduler.schedulers.blocking import BlockingScheduler
from parser.app.database import get_database, test_connection
from parser.app.parsers.twogis_parser import TwoGisParser
import logging
import yaml
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def run_parsers():
    db = get_database()
    config = load_config()

    if config["parsers"]["twogis"]["enabled"]:
        parser = TwoGisParser(db, config["parsers"]["twogis"])
        parser.parse()


def main():
    logger.info("Starting parser scheduler...")

    if not test_connection():
        logger.error("Cannot start scheduler - no database connection")
        return

    scheduler = BlockingScheduler()

    # Запуск каждый день в полночь (00:00)
    scheduler.add_job(run_parsers, "cron", hour=0, minute=0, id="parser_job")

    logger.info("Scheduler configured to run daily at midnight. Running initial parse...")
    run_parsers()

    logger.info("Starting scheduler loop...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


if __name__ == "__main__":
    main()
