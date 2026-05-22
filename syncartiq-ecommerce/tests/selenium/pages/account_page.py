"""Account pages object."""
from __future__ import annotations

import time
from selenium.webdriver.common.by import By
from .base_page import BasePage


class AccountPage(BasePage):
    # Account layout sidebar uses href="/account/profile" etc.
    PROFILE_LINK = (By.CSS_SELECTOR, "a[href='/account/profile']")
    ADDRESSES_LINK = (By.CSS_SELECTOR, "a[href='/account/addresses']")
    ORDERS_LINK = (By.CSS_SELECTOR, "a[href='/account/orders']")
    WELCOME_HEADING = (By.CSS_SELECTOR, "h1, h2")

    def navigate(self) -> None:
        self.navigate_to("/account")

    def go_to_profile(self) -> None:
        self.navigate_to("/account/profile")

    def go_to_addresses(self) -> None:
        self.navigate_to("/account/addresses")

    def go_to_orders(self) -> None:
        self.navigate_to("/account/orders")


class ProfilePage(BasePage):
    # Profile page inputs use placeholder not name attributes
    FIRST_NAME = (By.CSS_SELECTOR, "input[placeholder='John']")
    LAST_NAME = (By.CSS_SELECTOR, "input[placeholder='Doe']")
    PHONE = (By.CSS_SELECTOR, "input[placeholder='+91 98765 43210']")
    SAVE_BTN = (By.XPATH, "//button[contains(text(),'Save Changes') or contains(text(),'Saving')]")
    SUCCESS_MSG = (By.CSS_SELECTOR, ".bg-emerald-50")
    ERROR_MSG = (By.CSS_SELECTOR, ".bg-red-50")

    def navigate(self) -> None:
        self.navigate_to("/account/profile")

    def update_first_name(self, name: str) -> None:
        self.type_text(*self.FIRST_NAME, name)

    def save(self) -> None:
        self.click(*self.SAVE_BTN)

    def get_success_message(self) -> str:
        if self.is_present(*self.SUCCESS_MSG, timeout=5):
            return self.get_text(*self.SUCCESS_MSG)
        return ""

    def get_error_message(self) -> str:
        if self.is_present(*self.ERROR_MSG, timeout=5):
            return self.get_text(*self.ERROR_MSG)
        return ""


class AddressesPage(BasePage):
    # "Add Address" button text is "+ Add Address" (from page source)
    ADD_ADDRESS_BTN = (By.XPATH, "//button[contains(., 'Add Address')]")
    ADDRESS_CARDS = (By.XPATH, "//div[contains(@class,'space-y')]//div[contains(@class,'border') or contains(@class,'rounded')]")
    DELETE_BUTTONS = (By.XPATH, "//button[contains(text(),'Delete') or contains(text(),'Remove')]")
    EDIT_BUTTONS = (By.XPATH, "//button[contains(text(),'Edit')]")
    # AddressForm field placeholders (from AddressForm.tsx)
    FORM_FULL_NAME = (By.CSS_SELECTOR, "input[placeholder='John Doe']")
    FORM_PHONE = (By.CSS_SELECTOR, "input[placeholder='+91 98765 43210']")
    FORM_LINE1 = (By.CSS_SELECTOR, "input[placeholder='House / Flat / Block No.']")
    FORM_CITY = (By.CSS_SELECTOR, "input[placeholder='Mumbai']")
    FORM_STATE = (By.CSS_SELECTOR, "input[placeholder='Maharashtra']")
    FORM_POSTAL = (By.CSS_SELECTOR, "input[placeholder='400001']")
    FORM_SUBMIT = (By.XPATH, "//button[contains(text(),'Save Address') or contains(text(),'Saving')]")
    SUCCESS_TOAST = (By.XPATH, "//div[contains(@class,'toast') or contains(@class,'success') or contains(@class,'bg-emerald')]")
    EMPTY_STATE = (By.XPATH, "//p[contains(text(),'No addresses') or contains(text(),'no saved')]")

    def navigate(self) -> None:
        self.navigate_to("/account/addresses")

    def get_address_count(self) -> int:
        return len(self.find_all(*self.ADDRESS_CARDS, timeout=8))

    def click_add_address(self) -> None:
        self.click(*self.ADD_ADDRESS_BTN)

    def fill_address_form(self, data: dict) -> None:
        fields = [
            (self.FORM_FULL_NAME, data.get("full_name", "Test User")),
            (self.FORM_PHONE, data.get("phone_number", "9876543210")),
            (self.FORM_LINE1, data.get("address_line_1", "123 Test Street")),
            (self.FORM_CITY, data.get("city", "Mumbai")),
            (self.FORM_STATE, data.get("state", "Maharashtra")),
            (self.FORM_POSTAL, data.get("postal_code", "400001")),
        ]
        for locator, value in fields:
            if self.is_present(*locator, timeout=3):
                self.type_text(*locator, value)

    def submit_form(self) -> None:
        self.click(*self.FORM_SUBMIT)
        time.sleep(1)

    def delete_first_address(self) -> None:
        btns = self.find_all(*self.DELETE_BUTTONS, timeout=5)
        if btns:
            btns[0].click()
            # Confirm dialog if present
            time.sleep(0.5)
            try:
                from selenium.webdriver.common.by import By
                confirm_btn = self.find_clickable(
                    By.XPATH,
                    "//button[text()='Delete' or text()='Confirm' or text()='Yes']",
                    timeout=3,
                )
                confirm_btn.click()
            except Exception:
                pass


class OrdersPage(BasePage):
    ORDER_ROWS = (By.XPATH, "//div[contains(@class,'border') and .//a[contains(@href,'/account/orders/')]]")
    ORDER_LINKS = (By.XPATH, "//a[contains(@href,'/account/orders/') and not(contains(@href,'/account/orders') and string-length(@href) = string-length('/account/orders'))]")
    EMPTY_STATE = (By.XPATH, "//p[contains(text(),'No orders') or contains(text(),'no orders')]")
    PAGE_HEADING = (By.XPATH, "//h1[contains(text(),'Order') or contains(text(),'order')]")

    def navigate(self) -> None:
        self.navigate_to("/account/orders")

    def get_order_count(self) -> int:
        return len(self.find_all(*self.ORDER_LINKS, timeout=8))

    def has_orders(self) -> bool:
        return self.get_order_count() > 0

    def click_first_order(self) -> str:
        links = self.find_all(*self.ORDER_LINKS, timeout=8)
        if links:
            href = links[0].get_attribute("href") or ""
            links[0].click()
            return href
        return ""

    def is_empty(self) -> bool:
        return self.is_present(*self.EMPTY_STATE, timeout=5)
