"""Cart page object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class CartPage(BasePage):
    PAGE_HEADING = (By.XPATH, "//h1[contains(text(),'Shopping Cart')]")
    CART_ITEMS = (By.CSS_SELECTOR, ".bg-white.rounded-2xl [class*='border-b'], .bg-white.rounded-2xl > div")
    ITEM_NAMES = (By.XPATH, "//div[contains(@class,'bg-white')]//p[contains(@class,'font-semibold') or contains(@class,'font-medium')]")
    EMPTY_STATE = (By.XPATH, "//h3[contains(text(),'cart is empty')] | //p[contains(text(),'cart is empty')]")
    CHECKOUT_BTN = (By.XPATH, "//a[contains(@href,'/checkout')] | //button[contains(text(),'Checkout') or contains(text(),'Proceed')]")
    CONTINUE_SHOPPING = (By.XPATH, "//a[contains(text(),'Continue Shopping')]")

    # Per-item controls (use index or product name)
    QTY_INCREASE = (By.XPATH, "//button[text()='+']")
    QTY_DECREASE = (By.XPATH, "//button[text()='-']")
    REMOVE_BUTTONS = (By.XPATH, "//button[contains(text(),'Remove') or contains(@title,'Remove') or (contains(@class,'text-red') and not(text()))]")
    CLEAR_CART_BTN = (By.XPATH, "//button[contains(text(),'Clear Cart') or contains(text(),'Clear')]")

    # Summary
    SUBTOTAL = (By.XPATH, "//span[contains(text(),'Subtotal')]//following-sibling::span | //div[contains(text(),'Subtotal')]//span[contains(text(),'₹')]")
    GRAND_TOTAL = (By.XPATH, "//span[contains(text(),'Total')]//following-sibling::span | //p[contains(@class,'font-bold') and contains(text(),'₹')]")

    def navigate(self) -> None:
        self.navigate_to("/cart")

    def is_empty(self) -> bool:
        return self.is_present(*self.EMPTY_STATE, timeout=5)

    def has_items(self) -> bool:
        # Check for empty state first
        if self.is_present(*self.EMPTY_STATE, timeout=3):
            return False
        # Check for actual item content (quantity buttons or item names)
        qty_btns = self.find_all(*self.QTY_INCREASE, timeout=5)
        if qty_btns:
            return True
        item_names = self.find_all(*self.ITEM_NAMES, timeout=3)
        return len(item_names) > 0

    def get_item_names(self) -> list[str]:
        elements = self.find_all(*self.ITEM_NAMES, timeout=8)
        return [el.text.strip() for el in elements if el.text.strip()]

    def increase_first_item_qty(self) -> None:
        btns = self.find_all(*self.QTY_INCREASE, timeout=5)
        if btns:
            self.driver.execute_script("arguments[0].click();", btns[0])

    def remove_first_item(self) -> None:
        btns = self.find_all(*self.REMOVE_BUTTONS, timeout=5)
        if btns:
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", btns[0])
            import time; time.sleep(0.3)
            btns[0].click()

    def click_checkout(self) -> None:
        self.click(*self.CHECKOUT_BTN)
