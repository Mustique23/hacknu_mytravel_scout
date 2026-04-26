from pymongo import MongoClient
from motor.motor_asyncio import AsyncIOMotorClient
import os

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://mongo:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "hacknu")

COLLECTIONS = {
    "raw_data": "raw_organization_data",
    "organizations": "organizations",
    "ai_enrichments": "ai_enrichments"
}


def get_sync_db():
    client = MongoClient(MONGODB_URL)
    return client[DATABASE_NAME]


def get_async_db():
    client = AsyncIOMotorClient(MONGODB_URL)
    return client[DATABASE_NAME]
