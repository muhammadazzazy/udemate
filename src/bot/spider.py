"""Encapsulate common attributes and functionality between intermediary spiders."""

from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, as_completed
from logging import Logger
from urllib.parse import ParseResult, parse_qs, urlencode, urlparse, urlunparse

from config.bot import BaseConfig, SpiderConfig


class Spider(ABC):
    """Encapsulates shared attributes and abstract methods for intermediary scrapers."""

    def __init__(
        self, *, config: BaseConfig | SpiderConfig, urls: list[str], logger: Logger
    ) -> None:
        self.config = config
        self.urls = urls
        self.name = self.__class__.__name__
        self.logger = logger

    def clean(self, url: str) -> str:
        """Return clean Udemy link with coupon code."""
        parsed: ParseResult = urlparse(url)
        params: dict[str, list[str]] = parse_qs(parsed.query)
        udemy_url: str = params.get("u", [url])[0]
        udemy_parsed: ParseResult = urlparse(udemy_url)

        udemy_params: dict[str, list[str]] = parse_qs(udemy_parsed.query)

        clean_params: dict[str, list[str]] = {}
        if "couponCode" in udemy_params:
            clean_params["couponCode"] = udemy_params["couponCode"]

        clean_query: str = urlencode(clean_params, doseq=True)

        return urlunparse(udemy_parsed._replace(query=clean_query))

    def run(self) -> list[str]:
        """Return list of Udemy links extracted from intermediary website."""
        self.logger.info(
            "Processing %d intermediary links from %s...", len(self.urls), self.name
        )
        udemy_urls: list[str] = []
        with ThreadPoolExecutor(max_workers=self.config.threads) as executor:
            futures = {executor.submit(self.transform, url): url for url in self.urls}
            for future in as_completed(futures):
                result: str | None = future.result()
                if result and not result.startswith(
                    "https://www.udemy.com/course/draft"
                ):
                    udemy_urls.append(result)
        self.logger.info(
            "%s spider scraped %d Udemy links.", self.name, len(udemy_urls)
        )
        return sorted(set(udemy_urls))

    @abstractmethod
    def transform(self, url: str) -> str | None:
        """Return a Udemy link extracted from intermediary link."""
