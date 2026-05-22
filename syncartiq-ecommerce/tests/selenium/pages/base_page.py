"""Base page with common Selenium helpers."""
from __future__ import annotations

import os
import time
from typing import Optional

from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "..", "screenshots")
DEFAULT_TIMEOUT = 15


class BasePage:
    def __init__(self, driver: WebDriver, base_url: str = "http://localhost:3000"):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

    # ── Navigation ──────────────────────────────────────────────────────────

    def navigate_to(self, path: str = "") -> None:
        url = f"{self.base_url}{path}"
        self.driver.get(url)

    def current_url(self) -> str:
        return self.driver.current_url

    def wait_for_url_contains(self, fragment: str, timeout: int = DEFAULT_TIMEOUT) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.url_contains(fragment))
            return True
        except TimeoutException:
            return False

    def wait_for_url_not_contains(self, fragment: str, timeout: int = DEFAULT_TIMEOUT) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until_not(EC.url_contains(fragment))
            return True
        except TimeoutException:
            return False

    # ── Element helpers ──────────────────────────────────────────────────────

    def find(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.presence_of_element_located((by, locator))
        )

    def find_clickable(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.element_to_be_clickable((by, locator))
        )

    def find_all(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> list[WebElement]:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, locator))
            )
            return self.driver.find_elements(by, locator)
        except TimeoutException:
            return []

    def find_all_no_wait(self, by: str, locator: str) -> list[WebElement]:
        return self.driver.find_elements(by, locator)

    def is_present(self, by: str, locator: str, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((by, locator))
            )
            return True
        except TimeoutException:
            return False

    def is_visible(self, by: str, locator: str, timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located((by, locator))
            )
            return True
        except TimeoutException:
            return False

    def click(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> None:
        el = self.find_clickable(by, locator, timeout)
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        time.sleep(0.3)
        el.click()

    def type_text(self, by: str, locator: str, text: str, clear: bool = True) -> None:
        from selenium.webdriver.common.keys import Keys
        import platform
        el = self.find_clickable(by, locator)
        if clear:
            # React-compatible clear: select all then delete
            el.click()
            modifier = Keys.COMMAND if platform.system() == 'Darwin' else Keys.CONTROL
            el.send_keys(modifier + 'a')
            el.send_keys(Keys.DELETE)
        el.send_keys(text)

    def react_set_value(self, by: str, locator: str, text: str) -> None:
        """Set a React controlled input value using JavaScript + synthetic events.
        Use this when type_text doesn't update React's internal state."""
        el = self.find_clickable(by, locator)
        self.driver.execute_script(
            """
            var input = arguments[0];
            var value = arguments[1];
            var nativeInputValueSetter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value'
            ).set;
            nativeInputValueSetter.call(input, value);
            input.dispatchEvent(new Event('input', { bubbles: true }));
            input.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            el, text
        )

    def get_text(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> str:
        return self.find(by, locator, timeout).text.strip()

    def get_attribute(self, by: str, locator: str, attr: str) -> str:
        return self.find(by, locator).get_attribute(attr) or ""

    def wait_for_visible(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> WebElement:
        return WebDriverWait(self.driver, timeout).until(
            EC.visibility_of_element_located((by, locator))
        )

    def wait_for_invisible(self, by: str, locator: str, timeout: int = DEFAULT_TIMEOUT) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located((by, locator))
            )
            return True
        except TimeoutException:
            return False

    def wait_for_text(self, by: str, locator: str, text: str, timeout: int = DEFAULT_TIMEOUT) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.text_to_be_present_in_element((by, locator), text)
            )
            return True
        except TimeoutException:
            return False

    def scroll_to_bottom(self) -> None:
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    def scroll_to_top(self) -> None:
        self.driver.execute_script("window.scrollTo(0, 0);")

    # ── Screenshots ───────────────────────────────────────────────────────────

    def take_screenshot(self, name: str) -> str:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        filename = os.path.join(SCREENSHOT_DIR, f"{name}_{int(time.time())}.png")
        self.driver.save_screenshot(filename)
        return filename

    # ── Page loading ──────────────────────────────────────────────────────────

    def wait_for_page_load(self, timeout: int = DEFAULT_TIMEOUT) -> None:
        WebDriverWait(self.driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )

    def wait_for_spinner_gone(self, timeout: int = DEFAULT_TIMEOUT) -> None:
        try:
            WebDriverWait(self.driver, 3).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='spinner'], .animate-spin"))
            )
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located((By.CSS_SELECTOR, "[data-testid='spinner'], .animate-spin"))
            )
        except TimeoutException:
            pass
