"""Home page object."""
from __future__ import annotations

from selenium.webdriver.common.by import By
from .base_page import BasePage


class HomePage(BasePage):
    HERO_HEADING = (By.XPATH, "//h1[contains(text(),'Fresh Essentials')]")
    CATEGORY_SECTION = (By.XPATH, "//h2[contains(text(),'Shop by Category')]")
    CATEGORY_LINKS = (By.XPATH, "//section[.//h2[contains(text(),'Shop by Category')]]//a[contains(@href,'/categories/')]")
    PRODUCTS_SECTION = (By.XPATH, "//h2[contains(text(),'Trending Products')]")
    PRODUCT_CARDS = (By.CSS_SELECTOR, "[data-testid='product-card'], .group.bg-white.rounded-2xl.border")
    SHOP_NOW_LINK = (By.XPATH, "//a[text()='Shop Now']")
    BROWSE_ALL_LINK = (By.XPATH, "//a[text()='Browse All']")
    EXPLORE_LINK = (By.XPATH, "//a[text()='Explore All Products']")
    SEARCH_INPUT = (By.CSS_SELECTOR, "section input[type='search'], section input[placeholder*='Search']")

    def navigate(self) -> None:
        self.navigate_to("/")

    def get_category_count(self) -> int:
        links = self.find_all(*self.CATEGORY_LINKS, timeout=10)
        return len(links)

    def get_product_cards(self) -> list:
        return self.find_all(*self.PRODUCT_CARDS, timeout=10)

    def search(self, query: str) -> None:
        self.type_text(*self.SEARCH_INPUT, query)
        from selenium.webdriver.common.keys import Keys
        self.find(*self.SEARCH_INPUT).send_keys(Keys.ENTER)

    def click_first_category(self) -> str:
        links = self.find_all(*self.CATEGORY_LINKS, timeout=10)
        if links:
            href = links[0].get_attribute("href")
            self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", links[0])
            self.driver.execute_script("arguments[0].click();", links[0])
            return href or ""
        return ""

    def click_shop_now(self) -> None:
        el = self.find_clickable(*self.SHOP_NOW_LINK)
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
        self.driver.execute_script("arguments[0].click();", el)

    def hero_is_visible(self) -> bool:
        return self.is_visible(*self.HERO_HEADING)
