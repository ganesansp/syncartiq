"""Search / category listing page object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from .base_page import BasePage


class SearchPage(BasePage):
    SEARCH_INPUT = (By.CSS_SELECTOR, "input[type='search'], input[placeholder*='Search']")
    PRODUCT_CARDS = (By.CSS_SELECTOR, "a[href*='/products/']")
    PRODUCT_NAMES = (By.XPATH, "//a[contains(@href,'/products/')]//p[contains(@class,'font-semibold') or contains(@class,'font-medium')]")
    RESULTS_COUNT = (By.XPATH, "//p[contains(text(),'product') or contains(text(),'result') or contains(text(),'items')]")
    NO_RESULTS = (By.XPATH, "//p[contains(text(),'No products') or contains(text(),'no results')]")
    SORT_SELECT = (By.CSS_SELECTOR, "select[name='sort'], select")
    FILTER_PRICE_MIN = (By.CSS_SELECTOR, "input[placeholder*='Min'], input[name='price_min']")
    FILTER_PRICE_MAX = (By.CSS_SELECTOR, "input[placeholder*='Max'], input[name='price_max']")
    APPLY_FILTERS_BTN = (By.XPATH, "//button[contains(text(),'Apply') or contains(text(),'Filter')]")
    CLEAR_FILTERS_BTN = (By.XPATH, "//button[contains(text(),'Clear') or contains(text(),'Reset')]")
    PAGINATION_NEXT = (By.XPATH, "//button[contains(text(),'Next') or contains(@aria-label,'Next')]")
    CATEGORY_HEADING = (By.CSS_SELECTOR, "h1, h2")

    def navigate(self, query: str = "") -> None:
        path = f"/search?q={query}" if query else "/search"
        self.navigate_to(path)

    def search(self, query: str) -> None:
        inp = self.find_clickable(*self.SEARCH_INPUT)
        inp.clear()
        inp.send_keys(query)
        inp.send_keys(Keys.ENTER)

    def get_product_count(self) -> int:
        cards = self.find_all(*self.PRODUCT_CARDS, timeout=10)
        return len(cards)

    def get_product_names(self) -> list[str]:
        elements = self.find_all(*self.PRODUCT_NAMES, timeout=10)
        return [el.text.strip() for el in elements if el.text.strip()]

    def has_no_results(self) -> bool:
        return self.is_present(*self.NO_RESULTS, timeout=5)

    def click_first_product(self) -> str:
        cards = self.find_all(*self.PRODUCT_CARDS, timeout=10)
        if cards:
            href = cards[0].get_attribute("href") or ""
            cards[0].click()
            return href
        return ""

    def has_results(self) -> bool:
        return self.get_product_count() > 0
