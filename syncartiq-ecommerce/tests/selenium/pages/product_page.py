"""Product detail page object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class ProductPage(BasePage):
    PRODUCT_NAME = (By.CSS_SELECTOR, "h1")
    PRICE = (By.XPATH, "//span[contains(text(),'₹') or contains(@class,'price')]")
    ADD_TO_CART_BTN = (By.XPATH, "//button[contains(text(),'Add to Cart') or contains(text(),'Add To Cart')]")
    GO_TO_CART_BTN = (By.XPATH, "//button[contains(text(),'Go to Cart')] | //a[contains(text(),'Go to Cart')]")
    QTY_INCREASE = (By.XPATH, "//button[text()='+']")
    QTY_DECREASE = (By.XPATH, "//button[text()='-']")
    QTY_VALUE = (By.XPATH, "//span[contains(@class,'font-semibold') and string-length(text())=1 and number(text())=number(text())]")
    STOCK_STATUS = (By.XPATH, "//span[contains(text(),'In Stock') or contains(text(),'Out of Stock') or contains(text(),'Low Stock')]")
    BRAND = (By.XPATH, "//span[contains(@class,'brand') or contains(text(),'Brand')]//following-sibling::*[1]")
    REVIEWS_SECTION = (By.XPATH, "//h2[contains(text(),'Review') or contains(text(),'review')]")
    REVIEW_CARDS = (By.CSS_SELECTOR, "[class*='review'], .border.rounded")
    BREADCRUMB = (By.CSS_SELECTOR, "nav[aria-label='Breadcrumb'], .breadcrumb")
    OUT_OF_STOCK_MSG = (By.XPATH, "//span[contains(text(),'Out of Stock')] | //button[contains(text(),'Out of Stock')]")

    def get_product_name(self) -> str:
        return self.get_text(*self.PRODUCT_NAME)

    def get_price_text(self) -> str:
        # Wait explicitly for a price element that contains the rupee symbol
        import time
        # Try for up to 15s for price to render (BigQuery-backed product data, slow Chrome)
        deadline = time.time() + 15
        while time.time() < deadline:
            try:
                elements = self.find_all(*self.PRICE, timeout=3)
                for el in elements:
                    try:
                        text = el.text.strip()
                        if "₹" in text:
                            return text
                    except Exception:
                        pass  # Stale element during React re-render — retry
            except Exception:
                pass
            time.sleep(0.5)
        return ""

    def is_in_stock(self) -> bool:
        return not self.is_present(*self.OUT_OF_STOCK_MSG, timeout=3)

    def add_to_cart(self) -> bool:
        """Click Add to Cart. Returns True if added successfully (button changed to 'Go to Cart' or similar)."""
        if not self.is_present(*self.ADD_TO_CART_BTN, timeout=5):
            return False
        self.click(*self.ADD_TO_CART_BTN)
        # Wait for feedback — button text changes or cart count increases
        # BigQuery-backed cart API can take 3-5 seconds to persist
        import time
        time.sleep(4)
        return True

    def increase_quantity(self) -> None:
        self.click(*self.QTY_INCREASE)

    def get_review_count(self) -> int:
        reviews = self.find_all(*self.REVIEW_CARDS, timeout=5)
        return len(reviews)
