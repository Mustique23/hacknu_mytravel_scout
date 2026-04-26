from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
import os

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://mongo:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "hacknu")

client = AsyncIOMotorClient(MONGODB_URL)
db = client[DATABASE_NAME]


async def get_database():
    return db
