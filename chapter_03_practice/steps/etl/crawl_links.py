from typing import Annotated
from urllib.parse import urlparse

from crawlers.dispatcher import CrawelerDispatcher
from loguru import logger
from tqdm import tqdm
from zenml import get_step_context, step

from llm_engineering.domain.documents import UserDocument


@step
def crawl_links(user: UserDocument, links: list[str]) -> Annotated[list[str], "crawled_list"]:
  dispatcher = CrawelerDispatcher.build().register_linkedin().register_github().register_medium()
  logger.info(
    f"start to crawl {len(links)} links."
  )
  metadata = {}
  successfull_crawls = 0
  for link in tqdm(links):
    successfull_crawl, crawled_domain = _crawl_link(dispatcher, link, user)
    successfull_crawls += successfull_crawl
    metadata =_add_to_metadata(metadata, crawled_domain, successfull_crawl)

    step_context = get_step_context()
    step_context.add_output_metadata(output_name="crawled_link", metadata=metadata)

    logger.info(
      f"succesfully crawled {successfull_crawls / len(links)} links"
    )
    return links

def _crawl_link(dispatcher: CrawelerDispatcher, link: str, user: UserDocument) -> tuple[bool, str]:
  crawler = dispatcher.get_crawler(link)
  crawler_domain = urlparse(link).netloc

  try:
    crawler.extract(link=link, user=user)

    return (True, crawler_domain)

  except Exception as e:
    logger.info(
      f"An exception occured while crawling {e!s}"
    )

    return (False, crawler_domain)


def _add_to_metadata(metadata: dict, domain: str, successfull_crawls: bool) -> dict:
  if domain not in metadata:
    metadata[domain] = {}

  metadata[domain]["successfull"] = metadata.get(domain, {}).get("successfull", 0) + successfull_crawls
  metadata[domain]["total"] = metadata.get(domain, {}).get("total", 0) + 1

  return metadata
