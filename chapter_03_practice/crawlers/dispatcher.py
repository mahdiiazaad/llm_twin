from _typeshed import Self
import re
from urllib.parse import urlparse

from loguru import logger



class CrawlerDispatcher:
  def __init__(self) -> None:
    self._crawlers = {}

  @classmethod
  def build(cls) -> "CrawlerDispatcher":
    dispatcher = cls()

    return dispatcher

  def register_medium(self) -> "CrawlerDispatcher":
    self.register("https://medium.com", MediumCrawler)

  def register_linkedin(self) -> "CrawlerDispatcher":
    pass

  def register_github(self) -> "CrawlerDispatcher":
    pass

  def register(self, domain:str, crawler) -> None:
    parse_domain = urlparse(domain)
    domain = parse_domain.netloc

    self._crawlers[r"https://(www\.)?{}/*".format(re.escape(domain))] = crawler
