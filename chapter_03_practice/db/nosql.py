import uuid
from abc import ABC
from typing import Generic, Self, TypeVar

from loguru import logger  # pyright: ignore[reportMissingImports]
from pydantic import UUID4, BaseModel, Field
from pymongo import errors

from llm_engineering.domain.exceptions import ImproperlyConfigured
from llm_engineering.infrastructure.db.mongo import connection
from llm_engineering.settings import settings

# type varibale bound to the NoSQLBaseDocument and every document inherit from it
T = TypeVar("T", bound="NoSQLBaseDocument")
# create a handle to connect to the database
_database = connection.get_database(settings.DATABASE_NAME)


class NoSQLBaseDocument(BaseModel, ABC, Generic[T]):
  id : UUID4 = Field(default_factory=uuid.uuid4)

  def __eq__(self, value:object) -> bool:
    # two document concider equal to each other if they have the same class and same id
    if not isinstance(value, self.__class__):
      return False

    return self.id == value.id


  def __hash__(self) -> int:
    return hash(self.id)


  @classmethod
  def from_mongo(cls, data: dict) -> Self:
    """Conver _id (str object) into uuid object"""
    if not data:
      raise ValueError("Data is Empty")

    document_id = data.pop("_id")

    return cls(**dict(data, id=document_id))

  def to_mongo(self, **kwargs) -> dict:
    """Converts "id" UUID object to "_id" (str object)"""
    exclude_unset = kwargs.pop("exclude_unset", False)
    by_alias = kwargs.pop("by_alias", True)

    parsed = self.model_dump(
      exclude_unset=exclude_unset,
      by_alias=by_alias,
      **kwargs
    )
    # check if we have id in the dict and chage it to _id
    if "_id" not in parsed and "id" in parsed:
      parsed["_id"] = parsed.pop("id")
    # check if we have uuid instace within the dict and change it to str
    for key, value in parsed.items():
      if isinstance(value, uuid):
        parsed[key] = str(value)

    return parsed


  def model_dump(self, **kwargs) -> dict:
    dict_ = super().model_dump(**kwargs)

    for key, value in dict_.items():
      if isinstance(value, uuid.UUID):
        dict_[key] = str(value)

    return dict_

  def save(self, **kwargs) -> Self | None:
    collection = _database[self.get_collection_name()]

    try:
      collection.insert_one(self.to_mongo(**kwargs))
    except errors.WriteError:
      logger.exception("Failed to inset document.")
      return None
    else:
      return self

  @classmethod
  def get_or_create(cls, **filter_options) -> Self | None:
    """Try to retrive a document. if it doesnt exist, create a save a new one"""
    collection = _database[cls.get_collection_name()]

    try:
      instance = collection.find_one(filter_options)

      if instance:
        return cls.from_mongo(instance)

      new_instance = cls(**filter_options)
      new_instance.save()

    except errors.OperationFailure:
      logger.error(
        f"Failed to retrive document with filter options {filter_options}"
      )
      raise

    else:
      return new_instance

  @classmethod
  def bulk_insert(cls, documents:list[Self], **kwargs) -> bool:
    collection = _database[cls.get_collection_name()]

    try:
      collection.insert_many(
        doc.to_mongo for doc in documents
      )

    except (errors.WriteError, errors.BulkWriteError):
      logger.error(
        f"failed to insert document of type {cls.__name__}"
      )
      return False
    else:
      return True

  @classmethod
  def find(cls, **filter_options) -> Self | None:
    collection = _database[cls.get_collection_name()]

    try:
      instance = collection.find_one(filter_options)

      if instance:
        return cls.from_mongo(instance)

    except errors.OperationFailure:
      logger.error(
        f"faile to find the document with the filter options {filter_options}"
      )
      return None

    else:
      return None


  @classmethod
  def bulk_find(cls, **filter_options) -> list[Self]:
    collection = _database[cls.get_collection_name()]

    try:
      instances = collection.find(filter_options)


      return [
        document
        for instance in instances
        if (document := cls.from_mongo(instance)) is not None
      ]
    except errors.OperationFailure:
      logger.error(
        "filed to retrieve documents"
      )
      return []


  @classmethod
  def get_collection_name(cls) -> str:
    if not hasattr(cls, "Settings") or hasattr(cls.Settings, "name"):
      raise ImproperlyConfigured(
        "Document shoudl define an Settings configuration class with the name of the collection"
      )

    return cls.Settings.name
