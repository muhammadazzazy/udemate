"""Automatically enroll into free Udemy courses."""
import random
import time
from logging import Logger
from pathlib import Path

import undetected_chromedriver as uc
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from client.gmail import GmailClient
from config.bot import BotConfig
from utils.cache import Cache


class Udemy:
    """Autoenroll into free Udemy courses."""

    def __init__(self, *, cache: Cache, driver: uc.Chrome, urls: list[str],
                 config: BotConfig, logger: Logger) -> None:
        self.cache = cache
        self.driver = driver
        self.logger = logger
        self.config = config
        self.urls = urls
        self.wait = WebDriverWait(self.driver, timeout=self.config.timeout)

    def enter_email(self, email: str) -> None:
        """Enter email into login form."""
        self.logger.info('Entering email...')
        for retry in range(self.config.retries):
            try:
                container = self.wait.until(
                    EC.element_to_be_clickable(
                        (By.CSS_SELECTOR, ".ud-compact-form-control-container")))
                container.click()
                email_input = self.wait.until(
                    EC.visibility_of_element_located((By.NAME, 'email')))
                email_input.clear()
                email_input.send_keys(email)
                self.logger.info('Entered email successfully.')
                return
            except WebDriverException:
                self.logger.error(
                    'Error entering email (attempt %d/%d)',
                    retry+1,
                    self.config.retries
                )
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout))
        self.driver.quit()
        raise SystemExit(1)

    def click_login_btn(self) -> None:
        """Click on the 'Log in' button on Udemy homepage."""
        self.logger.info('Clicking Log in button...')
        for retry in range(self.config.retries):
            try:
                login_button: uc.WebElement = self.wait.until(EC.element_to_be_clickable((
                    By.LINK_TEXT,
                    'Log in'
                )))
                login_button.click()
                self.wait.until(
                    lambda driver: 'join/passwordless-auth' in driver.current_url
                )
            except WebDriverException:
                self.logger.error(
                    'Error clicking login button (attempt %d/%d)',
                    retry+1,
                    self.config.retries
                )
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout
                ))

    def click_purple_button(self, text: str) -> None:
        """Click on the 'Continue' button after entering email."""
        for retry in range(self.config.retries):
            try:
                continue_btn = self.wait.until(
                    EC.element_to_be_clickable(
                        (By.XPATH,
                         f"//button[.//span[normalize-space()='{text}']]")
                    )
                )
                continue_btn.click()
                return
            except WebDriverException:
                self.logger.error(
                    f'Error clicking {text} button (attempt %d/%d)',
                    retry+1,
                    self.config.retries
                )
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout
                ))

    def enter_code(self, code: str) -> bool:
        """Enter verification code into login form."""
        for retry in range(self.config.retries):
            try:
                container = self.wait.until(
                    EC.element_to_be_clickable(
                        (By.CSS_SELECTOR, '.ud-compact-form-control-container')))
                container.click()
                code_input = self.wait.until(
                    EC.visibility_of_element_located((
                        By.CSS_SELECTOR,
                        'input.ud-text-input.ud-text-input-medium.ud-text-sm.ud-compact-form-control')
                    )
                )
                code_input.clear()
                code_input.send_keys(code)
                self.logger.info(
                    'Entered 6-digit verification code successfully.')
                return True
            except WebDriverException:
                self.logger.error(
                    'Error entering 6-digit code (attempt %d/%d)',
                    retry+1,
                    self.config.retries
                )
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout))
        return False

    def has_reached_max_resend_attempts(self) -> bool:
        """Return True if email has reached maximum of resend attempts and False otherwise."""
        self.logger.info(
            'Checking if email has reached max resend attempts...'
        )
        # \\u2019 is the unicode representation of the right single quotation mark (’)
        message_xpath: str = (
            "//h2[contains(normalize-space(), "
            "\"You\u2019ve reached the maximum number of resend attempts. "
            "Please wait 15 minutes and retry.\") "
            "or contains(normalize-space(), 'Sorry, something went wrong.')]"
        )
        try:
            self.wait.until(EC.visibility_of_element_located(
                (By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def has_reached_max_session_count(self) -> bool:
        """Return True if email has reached maximum session count and False otherwise."""
        self.logger.info(
            'Checking if email has reached max session count...'
        )
        message_xpath: str = (
            "//h2[contains(normalize-space(), "
            "'You have reached the maximum session count for your account.')]"
        )
        try:
            self.wait.until(EC.visibility_of_element_located(
                (By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def login(self, email: str) -> None:
        """Log into Udemy account."""
        self.driver.get('https://www.udemy.com/')
        self.wait: WebDriverWait = WebDriverWait(
            self.driver, timeout=self.config.timeout)
        self.click_login_btn()
        self.enter_email(email)
        self.click_purple_button(text='Continue')
        if self.has_reached_max_resend_attempts():
            self.logger.error(
                '%s has reached max resend attempts.',
                email
            )
            self.driver.quit()
            raise SystemExit(1)
        gmail_client: GmailClient = GmailClient(
            client_secret=Path(self.config.gmail_client_secret)
        )
        time.sleep(self.config.timeout)
        code: str = gmail_client.get_verification_code()
        if not code:
            self.logger.error(
                'Failed to retrieve verification code from email.')
            raise SystemExit(1)
        self.logger.info('Retrieved verification code: %s', code)
        self.enter_code(code)
        self.logger.info('Entered verification code successfully.')
        time.sleep(self.config.timeout)
        self.click_purple_button(text='Log in')
        if self.has_reached_max_session_count():
            self.logger.error(
                '%s has reached max session count.',
                email
            )
            raise SystemExit(1)
        self.logger.info('Logged into Udemy successfully.')

    def get_enroll_button(self, text: str) -> uc.WebElement | None:
        """Get the first enroll button that is clickable."""
        button_xpath: str = (
            "//button[(@data-purpose='buy-now-button' or @data-purpose='buy-this-course-button')"
            f" and (contains(., '{text}'))]"
        )
        wait: WebDriverWait = WebDriverWait(
            self.driver, timeout=self.config.timeout)
        buttons: list[uc.WebElement] = wait.until(
            lambda driver: driver.find_elements(
                By.XPATH,
                button_xpath
            ))
        button = next(
            (b for b in buttons if b.is_displayed() and b.is_enabled()), None)
        return button

    def get_confirm_button(self) -> uc.WebElement | None:
        """Get the second enroll button that is clickable."""
        xp: str = '//*[@id="udemy"]/div[1]/div[2]/div/div/div/aside/div/div/div[2]/div[2]/button[1]'
        wait: WebDriverWait = WebDriverWait(
            self.driver, timeout=self.config.timeout)
        confirm_button: uc.WebElement = wait.until(EC.element_to_be_clickable((
            By.XPATH,
            xp
        )))
        return confirm_button

    def is_owned(self) -> bool:
        """Return a flag indicating whether a course is owned."""
        self.logger.info('Checking if course is owned...')
        try:
            _button: uc.WebElement | None = self.get_enroll_button(
                text='Go to course')
            return True
        except WebDriverException:
            return False

    def is_paid(self) -> bool:
        """Return a flag whether course is paid."""
        self.logger.info('Checking if course is paid...')
        try:
            _button: uc.WebElement = self.get_enroll_button(text='Buy now')
            return True
        except WebDriverException:
            return False

    def is_unavailable(self) -> bool:
        """Return a flag indicating whether the course is not accepting enrollments."""
        self.logger.info('Checking if course is unavailable...')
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
            self.wait.until(EC.visibility_of_element_located(
                (By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def is_private(self) -> bool:
        """Return a flag indicating whether the course is private."""
        self.logger.info('Checking if course is private...')
        message_xpath: str = (
            "//h1[contains(normalize-space(), "
            "'This is a private course.')]"
        )
        try:
            self.wait.until(EC.visibility_of_element_located(
                (By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def is_not_found(self) -> bool:
        """Return a flag indicating whether the page is not found (404)."""
        self.logger.info('Checking if page is not found (404)...')
        message_xpath: str = (
            "//h1[contains(normalize-space(), "
            "'We can\\u2019t find the page you\\u2019re looking for')]"
        )
        try:
            self.wait.until(EC.visibility_of_element_located(
                (By.XPATH, message_xpath)))
            return True
        except WebDriverException:
            return False

    def is_free(self) -> bool:
        """Return a flag indicating whether a course is free."""
        self.logger.info('Checking if course is free...')
        free_course_xpath: str = (
            "//span[(@class='ud-text-sm') and contains(normalize-space(), "
            "'Free course')]"
        )
        try:
            self.wait.until(EC.visibility_of_element_located(
                (By.XPATH, free_course_xpath)))
            return True
        except WebDriverException:
            return False

    def click_radio_button(self) -> None:
        """Click on the radio button for free course enrollment."""
        self.logger.info('Clicking radio button for free course enrollment...')
        wait: WebDriverWait = WebDriverWait(
            self.driver, timeout=self.config.timeout)
        button_xpath: str = (
            "//span[contains(text(), 'Buy individual course')]"
        )
        for attempt in range(self.config.retries):
            try:
                radio_button: uc.WebElement = wait.until(
                    EC.element_to_be_clickable((By.XPATH, button_xpath))
                )
                radio_button.click()
                self.logger.info('Clicked radio button successfully.')
                return
            except WebDriverException:
                self.logger.warning('Failed to click radio button (attempt %d/%d) failed.',
                                    attempt+1,
                                    self.config.retries)
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout))

    def click_enroll_now(self) -> None:
        """Scan for first 'Enroll now' button and click on it."""
        self.logger.info('Clicking first Enroll now button...')
        for attempt in range(self.config.retries):
            try:
                enroll_button: uc.WebElement = self.get_enroll_button(
                    text='Enroll now')
                enroll_button.click()
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout))
                self.logger.info(
                    'Clicked Enroll now button successfully (attempt %d/%d).',
                    attempt+1,
                    self.config.retries
                )
                return
            except (WebDriverException, AttributeError):
                self.logger.warning('Failed to click Enroll now button (attempt %d/%d).',
                                    attempt+1,
                                    self.config.retries)
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout))
                continue

    def confirm(self) -> None:
        """Scan for final 'Enroll now' button and click on it."""
        self.logger.info('Clicking final Enroll now button...')
        for attempt in range(self.config.retries):
            try:
                confirm_button: uc.WebElement = self.get_confirm_button()
                confirm_button.click()
                self.wait.until(
                    lambda driver: 'cart/success' in driver.current_url
                )
                self.logger.info('Clicked final Enroll now button successfully (attempt %d/%d).',
                                 attempt+1,
                                 self.config.retries)
                return
            except WebDriverException:
                self.logger.warning('Failed to click final Enroll now button (attempt %d/%d).',
                                    attempt+1,
                                    self.config.retries)
                time.sleep(random.uniform(
                    self.config.timeout/2, self.config.timeout))

    def enroll(self, course_name: str) -> None:
        """Orchestrate enrollment flow for free Udemy course."""
        self.logger.info('Enrolling into %s', course_name)
        flag: bool = self.is_free()
        if not flag:
            self.click_radio_button()
        self.click_enroll_now()
        if flag and 'cart/subscribe' in self.driver.current_url:
            self.logger.info('Successfully enrolled into %s.', course_name)
            return
        if not flag and 'payment/checkout' in self.driver.current_url:
            self.confirm()
            self.logger.info('Successfully enrolled into %s.', course_name)

    def get_course_slug(self, udemy_url: str) -> str | None:
        """Extract and return course slug from Udemy URL."""
        url_parts = udemy_url.split('/')
        if len(url_parts) <= 4:
            self.logger.warning(
                'Malformed Udemy URL (too few segments): %s. Skipping...', udemy_url)
            return None
        course_slug: str = url_parts[4]
        return course_slug

    def visit_course(self, udemy_url: str) -> bool:
        """Visit Udemy course page with retries and log warnings if any."""
        self.logger.info('Visiting %s', udemy_url)
        for attempt in range(self.config.retries):
            try:
                self.driver.get(udemy_url)
                self.logger.info('Successfully visited %s (attempt %d/%d)',
                                 udemy_url, attempt+1, self.config.retries)
                return True
            except WebDriverException:
                self.logger.warning('Failed to visit %s (attempt %d/%d)',
                                    udemy_url,
                                    attempt+1,
                                    self.config.retries)
                continue
        return False

    def run(self, email: str) -> None:
        """Orchestrate automatic enrollment into Udemy courses."""
        self.login(email)
        for udemy_url in self.urls:
            if not self.visit_course(udemy_url):
                self.logger.error(
                    'Failed to visit %s. Skipping...', udemy_url
                )
                continue
            self.cache.append_jsonl(
                filename='udemy.jsonl',
                url=udemy_url
            )
            if self.is_not_found():
                self.logger.info(
                    'Course not found (404). Skipping...'
                )
                continue
            if self.is_unavailable():
                self.logger.info(
                    'Course is not accepting enrollments. Skipping...'
                )
                continue
            if self.is_private():
                self.logger.info(
                    'Course is private. Skipping...'
                )
                continue
            course_name: str = self.driver.title
            if self.is_owned():
                self.logger.info('%s is owned. Skipping...', course_name)
            elif self.is_paid():
                self.logger.info('%s is paid. Skipping...', course_name)
            else:
                self.enroll(course_name)
