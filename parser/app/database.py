from pymongo import MongoClient
import os
import logging

logger = logging.getLogger(__name__)

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://mongo:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "hacknu")

client = MongoClient(MONGODB_URL)
db = client[DATABASE_NAME]


def get_database():
    return db


def test_connection():
    try:
        client.admin.command("ping")
        logger.info("Successfully connected to MongoDB")
        return True
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        return False
