import re
from urllib.parse import urlparse

from base_craweler import BaseCraweler
from custom_article_craweler import CustomArticleCraweler
from github_craweler import GithubCraweler
from linkedin_craweler import LinkedinCraweler
from loguru import logger
from medium_craweler import MediumCraweler


class CrawelerDispatcher:
  def __init__(self) -> None:
    self._crawlers = {}

  @classmethod
  def build(cls) -> "CrawelerDispatcher":
    dispatcher = cls()
    return dispatcher



  def register_medium(self) -> "CrawelerDispatcher":
    self.register("https://medium.com", MediumCraweler)
    return self

  def register_github(self) -> "CrawelerDispatcher":
    self.register("https://github.com", GithubCraweler)
    return self

  def register_linkedin(self) -> "CrawelerDispatcher":
    self.register("https://linkedin.com", LinkedinCraweler)
    return self


  def register(self, domain: str, crawler: type[BaseCraweler]) -> None:
    parsed_domain = urlparse(domain)
    domain = parsed_domain.netloc

    self._crawlers[rf"https://(www\.)?{re.escape(domain)}/*"] = crawler


  def get_crawler(self, url: str) -> BaseCraweler | None:
    for pattern, crawler in self._crawlers.items():
      if re.match(pattern, url):
        return crawler()

      else:
        logger.warning(
          f"No crawler found for {url}. defualring to custom crawler"
        )
        return CustomArticleCraweler()
