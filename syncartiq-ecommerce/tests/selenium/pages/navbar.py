"""Navbar component object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class Navbar(BasePage):
    LOGO = (By.XPATH, "//a[text()='SyncArtiq']")
    ACCOUNT_BUTTON = (By.XPATH, "//button[contains(.,'Sign In') or contains(@class,'rounded-lg') and .//svg]")
    CART_LINK = (By.CSS_SELECTOR, "a[href='/cart']")
    SEARCH_INPUT = (By.CSS_SELECTOR, "header input[type='search'], header input[placeholder*='Search']")
    USER_MENU = (By.CSS_SELECTOR, "header .absolute.right-0 a, header .absolute.right-0 button")

    SIGN_IN_LINK = (By.XPATH, "//div[contains(@class,'absolute') and contains(@class,'right-0')]//a[contains(@href,'/login')]")
    MY_ACCOUNT_LINK = (By.XPATH, "//div[contains(@class,'absolute')]//a[text()='My Account']")
    ORDERS_LINK = (By.XPATH, "//div[contains(@class,'absolute')]//a[text()='Orders']")
    SIGN_OUT_BTN = (By.XPATH, "//div[contains(@class,'absolute')]//button[text()='Sign Out']")
    CART_BADGE = (By.XPATH, "//a[@href='/cart']//span[contains(@class,'bg-emerald')]")

    def open_user_menu(self) -> None:
        # Click the account/user icon button in nav
        btn = self.find_clickable(
            By.XPATH,
            "//header//button[contains(@class,'rounded-lg') or .//svg[contains(@viewBox,'0 0 24 24')]]",
        )
        btn.click()

    def logout(self) -> None:
        self.open_user_menu()
        self.click(*self.SIGN_OUT_BTN)

    def go_to_account(self) -> None:
        self.open_user_menu()
        self.click(*self.MY_ACCOUNT_LINK)

    def go_to_orders(self) -> None:
        self.open_user_menu()
        self.click(*self.ORDERS_LINK)

    def get_cart_count(self) -> int:
        if self.is_present(*self.CART_BADGE, timeout=3):
            try:
                return int(self.get_text(*self.CART_BADGE))
            except ValueError:
                return 0
        return 0

    def is_authenticated(self) -> bool:
        """Returns True if user menu shows authenticated state (no 'Sign In' text)."""
        btn = self.find(
            By.XPATH,
            "//header//button[contains(@class,'rounded-lg') or .//svg]",
        )
        text = btn.text.strip()
        return "Sign In" not in text and len(text) > 0 and text != ""
