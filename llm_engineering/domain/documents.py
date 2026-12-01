from abc import ABC

from pydantic import UUID4, Field

from chapter_03_practice.db.nosql import NoSQLBaseDocument
from llm_engineering.domain.types import DataCategory


class User_document(NoSQLBaseDocument):
  first_name: str
  last_name: str

  class Settings:
    name = "users"

  @property
  def full_name(self) -> str:
    return f"{self.first_name} {self.last_name}"

# for each document we expect a content dictionary the platform name
class Document(NoSQLBaseDocument, ABC):
  content: dict
  platform: str
  author_id : UUID4 = Field(alias="author_id")
  author_full_name: str = Field(alias="author_full_name")


class RepositoryDocument(Document):
  name: str
  link: str

  class Settings:
    name = DataCategory.REPOSITORIES


class PostDocument(Document):
  image: str | None = None
  link: str | None = None

  class Settings:
    name = DataCategory.POSTS


class ArticleDocument(Document):
  link: str

  class Settings:
    name = DataCategory.ARTICLES
