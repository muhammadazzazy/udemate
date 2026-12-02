"""Automatically enroll into free Udemy courses."""

from logging import Logger
from pathlib import Path

import undetected_chromedriver as uc
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from client.gmail import GmailClient
from config.bot import BotConfig
from utils.cache import Cache


class Udemy:
    """Autoenroll into free Udemy courses."""

    def __init__(
        self,
        *,
        cache: Cache,
        driver: uc.Chrome,
        urls: list[str],
        config: BotConfig,
        logger: Logger,
    ) -> None:
        self.cache = cache
        self.driver = driver
        self.logger = logger
        self.config = config
        self.urls = urls

    def enter_email(self, *, email: str, wait: WebDriverWait) -> None:
        """Enter email into login form."""
        self.logger.info("Entering email...")
        for retry in range(self.config.retries):
            try:
                container = wait.until(
                    EC.element_to_be_clickable(
                        (By.CSS_SELECTOR, ".ud-compact-form-control-container")
                    )
                )
                container.click()
                email_input = wait.until(
                    EC.visibility_of_element_located((By.NAME, "email"))
                )
                email_input.clear()
                email_input.send_keys(email)
                self.logger.info("Entered email successfully.")
                return
            except WebDriverException:
                self.logger.error(
                    "Error entering email (attempt %d/%d)",
                    retry + 1,
                    self.config.retries,
                )
                continue
        raise WebDriverException

    def click_login_btn(self, wait: WebDriverWait) -> None:
        """Click on the 'Log in' button on Udemy homepage."""
        self.logger.info("Clicking Log in button...")
        for retry in range(self.config.retries):
            try:
                login_button: uc.WebElement = wait.until(
                    EC.element_to_be_clickable((By.LINK_TEXT, "Log in"))
                )
                login_button.click()
                wait.until(
                    lambda driver: "join/passwordless-auth" in driver.current_url
                )
                return
            except WebDriverException:
                self.logger.error(
                    "Error clicking login button (attempt %d/%d)",
                    retry + 1,
                    self.config.retries,
                )
                continue
        raise WebDriverException

    def click_purple_button(self, *, text: str, wait: WebDriverWait) -> None:
        """Click on the 'Continue' button after entering email."""
        for retry in range(self.config.retries):
            try:
                continue_btn = wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH, f"//button[.//span[normalize-space()='{text}']]")
                    )
                )
                continue_btn.click()
                return
            except WebDriverException:
                self.logger.error(
                    f"Error clicking {text} button (attempt %d/%d)",
                    retry + 1,
                    self.config.retries,
                )
        raise WebDriverException

    def enter_code(self, *, code: str, wait: WebDriverWait) -> None:
        """Enter verification code into login form."""
        for retry in range(self.config.retries):
            try:
                container = wait.until(
                    EC.element_to_be_clickable(
                        (By.CSS_SELECTOR, ".ud-compact-form-control-container")
                    )
                )
                container.click()
                code_input = wait.until(
                    EC.visibility_of_element_located(
                        (
                            By.CSS_SELECTOR,
                            "input.ud-text-input.ud-text-input-medium.ud-text-sm.ud-compact-form-control",
                        )
                    )
                )
                code_input.clear()
                code_input.send_keys(code)
                self.logger.info("Entered 6-digit verification code successfully.")
                return
            except WebDriverException:
                self.logger.error(
                    "Error entering 6-digit code (attempt %d/%d)",
                    retry + 1,
                    self.config.retries,
                )
        raise WebDriverException

    def has_reached_max_resend_attempts(self, wait: WebDriverWait) -> bool:
        """Return True if email has reached maximum of resend attempts and False otherwise."""
        self.logger.info("Checking if email has reached max resend attempts...")
        # \\u2019 is the unicode representation of the right single quotation mark (’)
        message_xpath: str = (
            "//h2[contains(normalize-space(), "
            '"You\u2019ve reached the maximum number of resend attempts. '
            'Please wait 15 minutes and retry.") '
            "or contains(normalize-space(), 'Sorry, something went wrong.')]"
        )
        try:
            wait.until(EC.visibility_of_element_located((By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def has_reached_max_session_count(self, wait: WebDriverWait) -> bool:
        """Return True if email has reached maximum session count and False otherwise."""
        self.logger.info("Checking if email has reached max session count...")
        message_xpath: str = (
            "//h2[contains(normalize-space(), "
            "'You have reached the maximum session count for your account.')]"
        )
        try:
            wait.until(EC.visibility_of_element_located((By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def login(self, *, email: str, wait: WebDriverWait) -> None:
        """Log into Udemy account."""
        self.driver.get("https://www.udemy.com/")

        try:
            self.click_login_btn(wait=wait)
            self.logger.info("Clicked Log in button successfully.")
            self.enter_email(email=email, wait=wait)
            self.logger.info("Entered email successfully.")
            self.click_purple_button(text="Continue", wait=wait)
            self.logger.info("Clicked Continue button successfully.")
        except WebDriverException:
            self.logger.error("Failed to log in with email: %s", email)
            self.driver.quit()
            raise SystemExit(1)

        if self.has_reached_max_resend_attempts(wait=wait):
            self.logger.error("%s has reached max resend attempts.", email)
            self.driver.quit()
            raise SystemExit(1)

        gmail_client: GmailClient = GmailClient(
            client_secret=Path(self.config.gmail_client_secret)
        )

        code: str = gmail_client.get_verification_code()
        if not code:
            self.logger.error("Failed to retrieve verification code from email.")
            self.driver.quit()
            raise SystemExit(1)
        self.logger.info("Retrieved verification code: %s", code)

        try:
            self.enter_code(code=code, wait=wait)
            self.logger.info("Entered verification code successfully.")
            self.click_purple_button(text="Log in", wait=wait)
            self.logger.info("Clicked Log in button successfully.")
        except WebDriverException:
            self.logger.error("Failed to complete login process.")
            self.driver.quit()
            raise SystemExit(1)

        if self.has_reached_max_session_count(wait=wait):
            self.logger.error("%s has reached max session count.", email)
            self.driver.quit()
            raise SystemExit(1)
        self.logger.info("Logged into Udemy successfully.")

    def get_purple_button(self, text: str, wait: WebDriverWait) -> uc.WebElement | None:
        """Get the first enroll button that is clickable."""
        button_xpath: str = (
            "//button[(@data-purpose='buy-now-button' or @data-purpose='buy-this-course-button')"
            f" and (contains(., '{text}'))]"
        )
        buttons: list[uc.WebElement] = wait.until(
            lambda driver: driver.find_elements(By.XPATH, button_xpath)
        )
        button = next((b for b in buttons if b.is_displayed() and b.is_enabled()), None)
        return button

    def get_confirm_button(self) -> uc.WebElement | None:
        """Get the second enroll button that is clickable."""
        xp: str = '//*[@id="udemy"]/div[1]/div[2]/div/div/div/aside/div/div/div[2]/div[2]/button[1]'
        wait: WebDriverWait = WebDriverWait(self.driver, timeout=self.config.timeout)
        confirm_button: uc.WebElement = wait.until(
            EC.element_to_be_clickable((By.XPATH, xp))
        )
        return confirm_button

    def is_unavailable(self, wait: WebDriverWait) -> bool:
        """Return a flag indicating whether the course is not accepting enrollments."""
        self.logger.info("Checking if course is unavailable...")
        message_xpath: str = (
            "//h2[contains(normalize-space(), "
            "'Sorry, this course is no longer accepting enrollments.')]"
            " | "
            "//button["
            "(@data-purpose='buy-now-button') "
            "and normalize-space()='Unavailable'"
            "]"
        )
        try:
            wait.until(EC.visibility_of_element_located((By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def is_private(self, wait: WebDriverWait) -> bool:
        """Return a flag indicating whether the course is private."""
        self.logger.info("Checking if course is private...")
        message_xpath: str = (
            "//h1[contains(normalize-space(), 'This is a private course.')]"
        )
        try:
            wait.until(EC.visibility_of_element_located((By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def is_not_found(self, wait: WebDriverWait) -> bool:
        """Return a flag indicating whether the page is not found (404)."""
        self.logger.info("Checking if page is not found (404)...")
        message_xpath: str = (
            "//h1[contains(normalize-space(), "
            "'We can\\u2019t find the page you\\u2019re looking for')]"
        )
        try:
            wait.until(EC.visibility_of_element_located((By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def is_free(self, wait: WebDriverWait) -> bool:
        """Return a flag indicating whether a course is free."""
        self.logger.info("Checking if course is free...")
        free_course_xpath: str = (
            "//span[(@class='ud-text-sm') and contains(normalize-space(), "
            "'Free course')]"
        )
        try:
            wait.until(EC.visibility_of_element_located((By.XPATH, free_course_xpath)))
            return True
        except WebDriverException:
            return False

    # This method is made private to avoid exceeding the maximum number of methods in a class in Python, which is 20 based on Pylint.
    def _get_visible_course_price(self, driver: uc.Chrome) -> str | None:
        """Return visible course price text when it has loaded."""
        for element in driver.find_elements(
            By.CSS_SELECTOR, "[data-purpose='course-price-text']"
        ):
            if element.is_displayed():
                price: str = element.text.strip()
                if price:
                    return price
        return None

    def is_paid(self, wait: WebDriverWait) -> bool | None:
        """Return the paid status, or None if the price does not load."""
        self.logger.info("Checking if course is paid...")
        try:
            price: str = wait.until(self._get_visible_course_price)
        except TimeoutException:
            self.logger.warning("Course price did not load.")
            return None

        return "free" not in price.casefold()

    def click_radio_button(self, wait: WebDriverWait) -> None:
        """Click on the radio button for course enrollment."""
        self.logger.info("Clicking radio button for course enrollment...")
        button_xpath: str = "//span[contains(text(), 'Buy individual course')]"
        for attempt in range(self.config.retries):
            try:
                radio_button: uc.WebElement = wait.until(
                    EC.element_to_be_clickable((By.XPATH, button_xpath))
                )
                radio_button.click()
                self.logger.info("Clicked radio button successfully.")
                return
            except WebDriverException:
                self.logger.warning(
                    "Failed to click radio button (attempt %d/%d) failed.",
                    attempt + 1,
                    self.config.retries,
                )
        raise WebDriverException

    def click_enroll_now(self, wait: WebDriverWait) -> None:
        """Scan for first 'Enroll now' button and click on it."""
        self.logger.info("Clicking first Enroll now button...")
        for attempt in range(self.config.retries):
            try:
                enroll_button: uc.WebElement = self.get_purple_button(
                    text="Enroll now", wait=wait
                )
                enroll_button.click()
                self.logger.info(
                    "Clicked Enroll now button successfully (attempt %d/%d).",
                    attempt + 1,
                    self.config.retries,
                )
                return
            except (WebDriverException, AttributeError):
                self.logger.warning(
                    "Failed to click Enroll now button (attempt %d/%d).",
                    attempt + 1,
                    self.config.retries,
                )
                continue
        raise WebDriverException

    def confirm(self, wait: WebDriverWait) -> None:
        """Scan for final 'Enroll now' button and click on it."""
        self.logger.info("Clicking final Enroll now button...")
        for attempt in range(self.config.retries):
            try:
                confirm_button: uc.WebElement = self.get_confirm_button()
                confirm_button.click()
                wait.until(lambda driver: "cart/success" in driver.current_url)
                self.logger.info(
                    "Clicked final Enroll now button successfully (attempt %d/%d).",
                    attempt + 1,
                    self.config.retries,
                )
                return
            except WebDriverException:
                self.logger.warning(
                    "Failed to click final Enroll now button (attempt %d/%d).",
                    attempt + 1,
                    self.config.retries,
                )
                continue
        raise WebDriverException

    def visit_course(self, udemy_url: str) -> None:
        """Visit Udemy course page with retries and log warnings if any."""
        self.logger.info("Visiting %s", udemy_url)
        for attempt in range(self.config.retries):
            try:
                self.driver.get(udemy_url)
                self.logger.info(
                    "Successfully visited %s (attempt %d/%d)",
                    udemy_url,
                    attempt + 1,
                    self.config.retries,
                )
                return
            except WebDriverException:
                self.logger.warning(
                    "Failed to visit %s (attempt %d/%d)",
                    udemy_url,
                    attempt + 1,
                    self.config.retries,
                )
                continue
        raise WebDriverException

    def enroll(self, course_name: str, wait: WebDriverWait) -> None:
        """Enroll in a free Udemy course."""
        self.logger.info("Enrolling into %s", course_name)

        flag: bool = self.is_free(wait=wait)
        try:
            if not flag:
                self.click_radio_button(wait=wait)
            self.click_enroll_now(wait=wait)
            if flag and "cart/subscribe" in self.driver.current_url:
                self.logger.info("Successfully enrolled into %s.", course_name)
                return
            if not flag and "payment/checkout" in self.driver.current_url:
                self.confirm(wait=wait)
                self.logger.info("Successfully enrolled into %s.", course_name)
        except WebDriverException:
            self.logger.error("Failed to enroll into %s.", course_name)
            return

    def run(self, email: str) -> None:
        """Run the Udemy bot by logging in and enrolling in free courses."""
        wait: WebDriverWait = WebDriverWait(self.driver, timeout=self.config.timeout)
        self.login(email=email, wait=wait)
        for udemy_url in self.urls:
            try:
                self.visit_course(udemy_url)
            except WebDriverException:
                self.logger.error("Failed to visit %s. Skipping...", udemy_url)
                continue
            self.cache.append_jsonl(filename="udemy.jsonl", url=udemy_url)
            if self.is_not_found(wait=wait):
                self.logger.info("Course not found (404). Skipping...")
                continue
            if self.is_unavailable(wait=wait):
                self.logger.info("Course is not accepting enrollments. Skipping...")
                continue
            if self.is_private(wait=wait):
                self.logger.info("Course is private. Skipping...")
                continue
            course_name: str = self.driver.title
            try:
                _purple_button: uc.WebElement | None = self.get_purple_button(
                    text="Go to course", wait=wait
                )
                self.logger.info("%s is owned. Skipping...", course_name)
                continue
            except WebDriverException:
                self.logger.info("%s is not owned.", course_name)

            is_paid: bool | None = self.is_paid(wait=wait)
            if is_paid:
                self.logger.info("%s is paid. Skipping...", course_name)
            elif is_paid is False:
                self.logger.info("%s is free. Attempting to enroll...", course_name)
                self.enroll(course_name=course_name, wait=wait)
            else:
                self.logger.warning(
                    "Could not determine if %s is paid. Skipping...",
                    course_name,
                )
