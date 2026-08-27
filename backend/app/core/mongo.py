from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from app.core.config import settings

_mongo_client: Optional[MongoClient] = None


def get_mongo_client() -> MongoClient:
    """
    Returns a singleton PyMongo MongoClient instance.
    """
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = MongoClient(
            settings.sync_mongo_uri,
            maxPoolSize=50,
            serverSelectionTimeoutMS=5000,
            connectTimeoutMS=5000
        )
    return _mongo_client


def get_mongo_db() -> Database:
    """
    Returns the default MongoDB database instance.
    """
    client = get_mongo_client()
    return client[settings.MONGO_DB]


def close_mongo_client() -> None:
    """
    Closes the MongoDB client connection.
    """
    global _mongo_client
    if _mongo_client is not None:
        _mongo_client.close()
        _mongo_client = None
