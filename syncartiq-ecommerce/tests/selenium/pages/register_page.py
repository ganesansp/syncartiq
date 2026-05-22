"""Register page object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class RegisterPage(BasePage):
    # Locators — inputs are in DOM order
    FIRST_NAME = (By.CSS_SELECTOR, "input[placeholder='John']")
    LAST_NAME = (By.CSS_SELECTOR, "input[placeholder='Doe']")
    EMAIL = (By.CSS_SELECTOR, "input[type='email']")
    PHONE = (By.CSS_SELECTOR, "input[placeholder*='+91']")
    PASSWORD = (By.XPATH, "(//input[@type='password'])[1]")
    CONFIRM = (By.XPATH, "(//input[@type='password'])[2]")
    SUBMIT = (By.CSS_SELECTOR, "form.space-y-4 button[type='submit']")
    ERROR = (By.CSS_SELECTOR, ".bg-red-50")
    LOGIN_LINK = (By.CSS_SELECTOR, "a[href='/login']")

    def navigate(self) -> None:
        self.navigate_to("/register")

    def register(
        self,
        first_name: str,
        last_name: str,
        email: str,
        password: str,
        phone: str = "",
    ) -> None:
        self.type_text(*self.FIRST_NAME, first_name)
        self.type_text(*self.LAST_NAME, last_name)
        self.type_text(*self.EMAIL, email)
        if phone:
            self.type_text(*self.PHONE, phone)
        self.type_text(*self.PASSWORD, password)
        self.type_text(*self.CONFIRM, password)
        self.click(*self.SUBMIT)

    def get_error(self) -> str:
        if self.is_present(*self.ERROR, timeout=5):
            return self.get_text(*self.ERROR)
        return ""
