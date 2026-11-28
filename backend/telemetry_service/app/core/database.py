
import os

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

MONGODB_URL = os.getenv(
    "MONGODB_URL",
    "mongodb://127.0.0.1:27018",
)

client = MongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000,
)

database = client["cloudpulse_db"]

telemetry_collection = database["telemetry"]


def check_mongodb_connection() -> bool:
    """Check whether MongoDB is reachable."""

    try:
        client.admin.command("ping")
        return True
    except ConnectionFailure:
        return False
