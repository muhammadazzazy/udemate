"""
Scrape intermediary links from Reddit and Telegram,
convert intermediary links to Udemy links with coupons,
and automate course enrollment.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from logging import Logger
from pathlib import Path
from typing import Any

import undetected_chromedriver as uc

from bot.deelcart import Deelcart
from bot.easy_learning import EasyLearning
from bot.idownloadcoupon import IDownloadCoupon
from bot.invent_high import InventHigh
from bot.real_discount import RealDiscount
from bot.udemy import Udemy
from bot.webhelperapp import WebHelperApp
from client.get_refresh_token import get_refresh_token
from client.reddit import RedditClient
from client.telegram import TelegramBot
from config.bot import BotConfig, SpiderConfig
from config.reddit import RedditConfig, SubredditConfig, create_subreddit_configs
from config.settings import FORMATTED_DATE, GUISettings, HeadlessSettings, Settings
from utils.cache import Cache
from utils.logger import log_to_file
from web.brave import Brave
from web.google_chrome import GoogleChrome


class Udemate:
    """Control the flow of Udemate."""

    def __init__(
        self, *, settings: GUISettings | HeadlessSettings | Settings, logger: Logger
    ) -> None:
        self.cache = Cache(data_dir=settings.data_dir, logger=logger)
        self.config = settings
        self.logger = logger
        self.browser = self.select_browser()

    def select_browser(self) -> Brave | GoogleChrome:
        """Return a Google Chrome or Brave browser instance based on the user data directory."""
        if "brave" in self.config.user_data_dir.lower():
            browser = Brave(
                browser_version_main=self.config.browser_version_main,
                user_data_dir=self.config.user_data_dir,
                logger=self.logger,
            )
            return browser
        if "chrome" in self.config.user_data_dir.lower():
            browser = GoogleChrome(
                browser_version_main=self.config.browser_version_main,
                user_data_dir=self.config.user_data_dir,
                logger=self.logger,
            )
            return browser
        self.logger.error("Unsupported browser. Please use Brave or Google Chrome.")
        raise SystemExit(1)

    def setup_reddit_client(self) -> RedditClient | None:
        """Return Reddit client associated with various subreddits."""
        if not self.config.reddit_client_id or not self.config.reddit_client_secret:
            self.logger.warning(
                "Reddit client ID and secret are required for collecting Reddit links."
            )
            return None
        reddit_config = RedditConfig(
            client_id=self.config.reddit_client_id,
            client_secret=self.config.reddit_client_secret,
            password=self.config.reddit_password,
            user_agent=self.config.reddit_user_agent,
            username=self.config.reddit_username,
        )
        subreddit_configs: list[SubredditConfig] = create_subreddit_configs(self.config)
        if self.config.reddit_password:
            reddit_client: RedditClient = RedditClient(
                config=reddit_config,
                subreddit_configs=subreddit_configs,
                logger=self.logger,
            )
        else:
            refresh_token: str = get_refresh_token(reddit_config)
            reddit_client: RedditClient = RedditClient(
                config=reddit_config,
                subreddit_configs=subreddit_configs,
                refresh_token=refresh_token,
                logger=self.logger,
            )
        return reddit_client

    def collect_reddit_links(self) -> dict[str, list[str]]:
        """Collect intermediary links from Reddit."""
        reddit_client: RedditClient | None = self.setup_reddit_client()
        if not reddit_client:
            return {}
        reddit_client.populate_submissions()
        reddit_intermediaries: list[str] = reddit_client.get_intermediaries()
        reddit_links: dict[str, list[str]] = reddit_client.collect_intermediary_urls(
            reddit_intermediaries
        )
        return reddit_links

    def collect_telegram_links(self) -> dict[str, list[str]]:
        """Collect intermediary links from Telegram."""
        if not self.config.telegram_api_id or not self.config.telegram_api_hash:
            self.logger.warning(
                "Telegram API ID and hash are required for collecting Telegram links."
            )
            return {}
        telegram_bot: TelegramBot = TelegramBot(
            name=self.config.telegram_session_name,
            api_id=self.config.telegram_api_id,
            api_hash=self.config.telegram_api_hash,
            logger=self.logger,
        )
        telegram_links: dict[str, list[str]] = telegram_bot.collect_intermediary_links()
        return telegram_links

    def initialize_spiders(
        self, intermediary_urls: dict[str, list[str]]
    ) -> dict[str, Any]:
        """Initialize spiders for each intermediary source."""
        spiders: dict[str, Any] = {}
        for intermediary, urls in intermediary_urls.items():
            match intermediary:
                case "deelcart":
                    headless_driver: uc.Chrome = self.browser.setup(headless=True)
                    spiders[intermediary] = Deelcart(
                        driver=headless_driver,
                        urls=urls,
                        config=SpiderConfig(
                            retries=self.config.deelcart_retries,
                            threads=self.config.deelcart_threads,
                            timeout=self.config.deelcart_timeout,
                        ),
                        logger=self.logger,
                    )
                case "easy_learning":
                    spiders[intermediary] = EasyLearning(
                        urls=urls,
                        config=SpiderConfig(
                            retries=self.config.easy_learning_retries,
                            threads=self.config.easy_learning_threads,
                            timeout=self.config.easy_learning_timeout,
                        ),
                        logger=self.logger,
                    )
                case "idownloadcoupon":
                    spiders[intermediary] = IDownloadCoupon(
                        urls=urls,
                        config=SpiderConfig(
                            retries=self.config.idownloadcoupon_retries,
                            threads=self.config.idownloadcoupon_threads,
                            timeout=self.config.idownloadcoupon_timeout,
                        ),
                        logger=self.logger,
                    )
                case "inventhigh":
                    spiders[intermediary] = InventHigh(
                        urls=urls,
                        config=SpiderConfig(
                            retries=self.config.inventhigh_retries,
                            threads=self.config.inventhigh_threads,
                            timeout=self.config.inventhigh_timeout,
                        ),
                        logger=self.logger,
                    )
                case "real":
                    headless_driver: uc.Chrome = self.browser.setup(headless=True)
                    spiders[intermediary] = RealDiscount(
                        driver=headless_driver,
                        urls=urls,
                        config=SpiderConfig(
                            retries=self.config.real_discount_retries,
                            threads=self.config.real_discount_threads,
                            timeout=self.config.real_discount_timeout,
                        ),
                        logger=self.logger,
                    )
                case "webhelperapp":
                    spiders[intermediary] = WebHelperApp(
                        urls=urls,
                        config=SpiderConfig(
                            retries=self.config.webhelperapp_retries,
                            threads=self.config.webhelperapp_threads,
                            timeout=self.config.webhelperapp_timeout,
                        ),
                        logger=self.logger,
                    )
        return spiders

    def scrape(self) -> list[str]:
        """Fetch list of Udemy links with coupons using intermediary spiders."""
        reddit_urls: dict[str, list[str]] = self.collect_reddit_links()
        telegram_urls: dict[str, list[str]] = self.collect_telegram_links()

        intermediary_urls: dict[str, list[str]] = {
            intermediary: urls.copy()
            for intermediary, urls in reddit_urls.items()
            if intermediary not in {"udemy", "reddit"}
        }

        for intermediary, urls in telegram_urls.items():
            if intermediary != "udemy":
                intermediary_urls.setdefault(intermediary, []).extend(urls)

        udemy_urls: list[str] = [url for url in reddit_urls.get("udemy", [])]

        for intermediary, urls in intermediary_urls.items():
            self.cache.write_json(data=urls, filename=f"{intermediary}.json")

        spiders: dict[str, Any] = self.initialize_spiders(intermediary_urls)
        if len(spiders) == 0:
            self.logger.warning("No intermediary links to scrape. Exiting...")
            if udemy_urls:
                self.cache.write_json(data=udemy_urls, filename="udemy.json")
                return udemy_urls
            return []

        with ThreadPoolExecutor(max_workers=min(8, len(spiders))) as executor:
            futures = {
                executor.submit(spider.run): intermediary
                for intermediary, spider in spiders.items()
            }
            for future in as_completed(futures):
                result: list[str] = future.result()
                udemy_urls.extend(result)
        udemy_urls: list[str] = sorted(set(udemy_urls))
        self.logger.info("Spiders scraped a total of %d Udemy links.", len(udemy_urls))
        self.cache.write_json(data=udemy_urls, filename="udemy.json")
        return udemy_urls

    def autoenroll(self, udemy_urls: list[str]) -> None:
        """Autoenroll into free Udemy courses using GUI browser."""
        udemy_urls: list[str] = self.cache.filter_urls("udemy")
        if not udemy_urls:
            self.logger.info("No new Udemy links to process. Exiting...")
            return
        gui_driver: uc.Chrome = self.browser.setup(headless=False)
        udemy: Udemy = Udemy(
            driver=gui_driver,
            cache=self.cache,
            config=BotConfig(
                retries=self.config.udemy_retries,
                timeout=self.config.udemy_timeout,
                gmail_client_secret=self.config.gmail_client_secret,
            ),
            logger=self.logger,
            urls=udemy_urls,
        )
        udemy.run(email=self.config.udemy_email)
        gui_driver.quit()

    def run(self, mode: str) -> None:
        """Run Udemate based on command-line arguments passed."""
        udemy_urls: list[str] = []
        logs_dir: Path = self.config.logs_dir / FORMATTED_DATE
        if mode in ("headless", "hybrid"):
            with log_to_file(self.logger, logs_dir / "headless.log"):
                udemy_urls = self.scrape()
        if mode in ("hybrid", "gui"):
            with log_to_file(self.logger, logs_dir / "gui.log"):
                self.autoenroll(udemy_urls)
