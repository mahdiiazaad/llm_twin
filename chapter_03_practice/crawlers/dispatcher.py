import re
from urllib.parse import urlparse

from loguru import logger

from base_craweler import BaseCraweler
from custom_article_craweler import CustomArticleCraweler
from github_craweler import GithubCraweler
from linkedin_craweler import LinkedinCraweler
from medium_craweler import MediumCraweler

class CrawelerDispatcher:
  def __init__(self) -> None:
    self._crawlers = {}
