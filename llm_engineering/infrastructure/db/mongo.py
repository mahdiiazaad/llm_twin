from loguru import logger
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

from llm_engineering.settings import settings


class MongoDatabaseConnector:
  _instance : (MongoClient | None) = None


  def __new__(cls) -> MongoClient:

    if cls._instance is None:
      try:
        cls._instance = MongoClient(settings.DATABASE_HOST)

      except ConnectionFailure as e:
        logger.error(f"Coudln't connect to the database {e!s}")

        raise

    logger.info(f"Connection to Mongodb with URI successful {settings.DATABASE_HOST}")

    return cls._instance



connection = MongoDatabaseConnector()
