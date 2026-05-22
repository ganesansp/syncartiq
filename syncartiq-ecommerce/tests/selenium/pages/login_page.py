"""Login page object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class LoginPage(BasePage):
    # Locators
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[type='email']")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[type='password']")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "form.space-y-4 button[type='submit']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, ".bg-red-50")
    REGISTER_LINK = (By.CSS_SELECTOR, "a[href='/register']")
    FORGOT_LINK = (By.CSS_SELECTOR, "a[href='/forgot-password']")

    def navigate(self) -> None:
        self.navigate_to("/login")

    def login(self, email: str, password: str) -> None:
        self.type_text(*self.EMAIL_INPUT, email)
        self.type_text(*self.PASSWORD_INPUT, password)
        self.click(*self.SUBMIT_BUTTON)

    def get_error(self) -> str:
        if self.is_present(*self.ERROR_MESSAGE, timeout=5):
            return self.get_text(*self.ERROR_MESSAGE)
        return ""

    def is_loading(self) -> bool:
        btn_text = self.get_text(*self.SUBMIT_BUTTON)
        return "Signing in" in btn_text
