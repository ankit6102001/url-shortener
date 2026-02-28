import motor.motor_asyncio
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import get_settings
from app.logger import logger

settings = get_settings()
client: AsyncIOMotorClient = None
database: AsyncIOMotorDatabase = None


async def connect_mongodb():
    global client, database
    try:
        client = motor.motor_asyncio.AsyncIOMotorClient(settings.mongodb_url)
        database = client.get_default_database()
        await client.admin.command('ping')
        logger.info("Connected to MongoDB")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongodb():
    global client
    if client:
        client.close()
        logger.info("Disconnected from MongoDB")


def get_database() -> AsyncIOMotorDatabase:
    return database
