"""Convert Real Discount links to Udemy links."""

from logging import Logger

import requests
import undetected_chromedriver as uc
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from urllib3.exceptions import ProtocolError, ReadTimeoutError

from bot.spider import Spider
from config.bot import SpiderConfig


class RealDiscount(Spider):
    """Get Udemy links with coupons from Real Discount."""

    def __init__(
        self, config: SpiderConfig, driver: uc.Chrome, urls: list[str], logger: Logger
    ) -> None:
        self.session = requests.Session()
        self.driver = driver
        super().__init__(config=config, urls=urls, logger=logger)

    def transform(self, url: str) -> str | None:
        """Return Udemy link from Real Discount link."""
        for attempt in range(self.config.retries):
            try:
                self.driver.get(url)
                wait: WebDriverWait = WebDriverWait(self.driver, self.config.timeout)
                link: uc.WebElement = wait.until(
                    EC.visibility_of_element_located(
                        (By.XPATH, "//a[contains(text(), 'Get Course')]")
                    )
                )
                href: str = link.get_attribute("href")
                udemy_url: str | None = self.clean(href)
                self.logger.info("%s ==> %s", url, udemy_url)
                return udemy_url
            except WebDriverException as e:
                self.logger.error(
                    "Attempt %d: Error fetching %s: %s", attempt + 1, url, str(e)
                )
                continue
        return None

    def run(self) -> list[str]:
        """Return list of Udemy links extracted from Real Discount."""
        self.logger.info("Processing %d links from Real Discount...", len(self.urls))
        udemy_urls: list[str] = []
        for url in self.urls:
            try:
                udemy_url: str = self.transform(url)
                if udemy_url:
                    self.logger.info("%s ==> %s", url, udemy_url)
                    udemy_urls.append(udemy_url)
            except WebDriverException as e:
                self.logger.error("Webdriver error for %s: %r", url, e)
                continue
            except ProtocolError as e:
                self.logger.error("Protocol error for %s: %r", url, e)
                continue
            except ReadTimeoutError as e:
                self.logger.error("Read timeout error for %s: %r", url, e)
                continue
        self.logger.info(
            "Real Discount spider scraped %d Udemy links.", len(udemy_urls)
        )
        self.driver.quit()
        return sorted(set(udemy_urls))
