"""Checkout flow page objects."""
from __future__ import annotations

import time
from selenium.webdriver.common.by import By
from .base_page import BasePage


class CheckoutPage(BasePage):
    """Generic checkout helpers shared across all checkout steps."""

    STEPS_INDICATOR = (By.XPATH, "//div[contains(@class,'step') or contains(@class,'Step')]//span | //ol//li")
    CONTINUE_BTN = (By.XPATH, "//button[contains(text(),'Continue') or contains(text(),'Proceed') or contains(text(),'Next')]")
    LOADING_SPINNER = (By.CSS_SELECTOR, ".animate-spin")

    def wait_for_step_loaded(self, timeout: int = 15) -> None:
        self.wait_for_spinner_gone(timeout)
        time.sleep(0.8)

    def click_continue(self) -> None:
        self.click(*self.CONTINUE_BTN)

    def navigate_to_checkout(self) -> None:
        self.navigate_to("/checkout")


class ShippingPage(CheckoutPage):
    ADDRESS_CARDS = (By.XPATH, "//div[contains(@class,'border') and (.//p or .//address)]")
    SELECT_ADDRESS_RADIOS = (By.CSS_SELECTOR, "input[type='radio']")
    ADD_ADDRESS_BTN = (By.XPATH, "//button[contains(text(),'Add') and contains(text(),'Address')] | //button[contains(text(),'New Address')]")
    CONTINUE_BTN = (By.XPATH, "//button[contains(text(),'Continue') or contains(text(),'Proceed')]")

    # Address form fields
    FULL_NAME = (By.CSS_SELECTOR, "input[placeholder*='Full Name'], input[name='full_name']")
    PHONE = (By.CSS_SELECTOR, "input[placeholder*='Phone'], input[name='phone_number']")
    ADDRESS_LINE_1 = (By.CSS_SELECTOR, "input[placeholder*='Address Line 1'], input[name='address_line_1']")
    ADDRESS_LINE_2 = (By.CSS_SELECTOR, "input[placeholder*='Address Line 2'], input[name='address_line_2']")
    CITY = (By.CSS_SELECTOR, "input[placeholder*='City'], input[name='city']")
    STATE = (By.CSS_SELECTOR, "input[placeholder*='State'], input[name='state']")
    POSTAL_CODE = (By.CSS_SELECTOR, "input[placeholder*='Postal'], input[placeholder*='PIN'], input[name='postal_code']")
    SAVE_ADDRESS_BTN = (By.XPATH, "//button[contains(text(),'Save') or contains(text(),'Add Address')]")

    def navigate(self) -> None:
        self.navigate_to("/checkout/shipping")

    def select_first_address(self) -> bool:
        radios = self.find_all(*self.SELECT_ADDRESS_RADIOS, timeout=8)
        if radios:
            self.driver.execute_script("arguments[0].click();", radios[0])
            return True
        return False

    def get_address_count(self) -> int:
        return len(self.find_all(*self.SELECT_ADDRESS_RADIOS, timeout=8))

    def click_continue(self) -> None:
        self.click(*self.CONTINUE_BTN)


class DeliveryPage(CheckoutPage):
    SHIPPING_METHOD_OPTIONS = (By.CSS_SELECTOR, "input[type='radio']")
    METHOD_LABELS = (By.XPATH, "//label[.//input[@type='radio']]//p | //div[contains(@class,'border')]//p[contains(@class,'font-')]")
    CONTINUE_BTN = (By.XPATH, "//button[contains(text(),'Continue') or contains(text(),'Proceed')]")

    def navigate(self) -> None:
        self.navigate_to("/checkout/delivery")

    def select_first_method(self) -> bool:
        options = self.find_all(*self.SHIPPING_METHOD_OPTIONS, timeout=10)
        if options:
            self.driver.execute_script("arguments[0].click();", options[0])
            return True
        return False

    def get_method_count(self) -> int:
        return len(self.find_all(*self.SHIPPING_METHOD_OPTIONS, timeout=10))


class BillingPage(CheckoutPage):
    ADDRESS_RADIOS = (By.CSS_SELECTOR, "input[type='radio']")
    CONTINUE_BTN = (By.XPATH, "//button[contains(text(),'Continue') or contains(text(),'Proceed')]")

    def navigate(self) -> None:
        self.navigate_to("/checkout/billing")

    def select_first_address(self) -> bool:
        radios = self.find_all(*self.ADDRESS_RADIOS, timeout=8)
        if radios:
            self.driver.execute_script("arguments[0].click();", radios[0])
            return True
        return False


class PaymentPage(CheckoutPage):
    PAYMENT_OPTIONS = (By.CSS_SELECTOR, "input[type='radio']")
    CONTINUE_BTN = (By.XPATH, "//button[contains(text(),'Continue') or contains(text(),'Proceed')]")

    def navigate(self) -> None:
        self.navigate_to("/checkout/payment")

    def select_first_payment(self) -> bool:
        options = self.find_all(*self.PAYMENT_OPTIONS, timeout=10)
        if options:
            self.driver.execute_script("arguments[0].click();", options[0])
            return True
        return False

    def get_option_count(self) -> int:
        return len(self.find_all(*self.PAYMENT_OPTIONS, timeout=10))


class ReviewPage(CheckoutPage):
    ORDER_SUMMARY = (By.XPATH, "//h2[contains(text(),'Review') or contains(text(),'Order Summary')]")
    PLACE_ORDER_BTN = (By.XPATH, "//button[contains(text(),'Place Order') or contains(text(),'Confirm Order')]")
    ITEMS_LIST = (By.XPATH, "//div[contains(@class,'border')]//p[contains(@class,'font-')]")
    TOTAL_AMOUNT = (By.XPATH, "//span[contains(text(),'Total')]//following-sibling::span | //p[contains(text(),'₹') and contains(@class,'font-bold')]")

    def navigate(self) -> None:
        self.navigate_to("/checkout/review")

    def place_order(self) -> None:
        self.click(*self.PLACE_ORDER_BTN)


class OrderConfirmationPage(CheckoutPage):
    SUCCESS_HEADING = (By.XPATH, "//h1[contains(text(),'Order') and (contains(text(),'Confirmed') or contains(text(),'Placed') or contains(text(),'Success'))]")
    ORDER_NUMBER = (By.XPATH, "//p[contains(text(),'ORD-') or contains(@class,'order-number')] | //span[contains(text(),'ORD-')]")
    CONTINUE_SHOPPING = (By.XPATH, "//a[contains(text(),'Continue Shopping') or contains(text(),'Shop')]")

    def is_confirmed(self) -> bool:
        return self.is_present(*self.SUCCESS_HEADING, timeout=10)

    def get_order_number(self) -> str:
        if self.is_present(*self.ORDER_NUMBER, timeout=5):
            return self.get_text(*self.ORDER_NUMBER)
        return ""
