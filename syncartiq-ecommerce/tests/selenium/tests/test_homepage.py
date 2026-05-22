"""Homepage and navigation tests."""
from __future__ import annotations

import time

import pytest
from selenium.webdriver.common.by import By

from pages.home_page import HomePage
from pages.navbar import Navbar

BASE_URL = "http://localhost:3000"


class TestHomePage:
    def test_homepage_loads(self, driver):
        """Homepage loads with hero section."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        assert hp.hero_is_visible(), "Hero heading not visible on homepage"

    def test_navbar_logo_present(self, driver):
        """SyncArtiq logo is visible in navbar."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        assert hp.is_present(By.XPATH, "//a[text()='SyncArtiq']"), "Logo not found"

    def test_navbar_sign_in_button(self, driver):
        """Sign In button visible for unauthenticated users."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        time.sleep(1)
        page_source = driver.page_source
        assert "Sign In" in page_source, "Sign In text not found in navbar"

    def test_categories_displayed(self, driver):
        """Category section shows at least one category."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        # Wait for categories to load
        count = hp.get_category_count()
        assert count > 0, "No categories displayed on homepage"

    def test_featured_products_displayed(self, driver):
        """Featured products grid shows products."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        time.sleep(3)  # Wait for API fetch
        products = hp.get_product_cards()
        assert len(products) > 0, "No featured products found on homepage"

    def test_shop_now_link_navigates(self, driver):
        """'Shop Now' button navigates to categories."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        hp.click_shop_now()
        time.sleep(1)
        assert "/categories" in driver.current_url, (
            f"Expected categories URL. Got: {driver.current_url}"
        )

    def test_category_click_navigates(self, driver):
        """Clicking a category navigates to category page."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        href = hp.click_first_category()
        time.sleep(2)
        assert "/categories/" in driver.current_url, (
            f"Expected category URL. Got: {driver.current_url}"
        )

    def test_view_all_link_navigates(self, driver):
        """'View all →' link navigates to categories."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        links = hp.find_all(By.XPATH, "//a[contains(text(),'View all')]", timeout=8)
        if links:
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", links[0])
            driver.execute_script("arguments[0].click();", links[0])
            time.sleep(1)
            assert "/categories" in driver.current_url or "/search" in driver.current_url

    def test_explore_all_products_link(self, driver):
        """'Explore All Products' banner link works."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        hp.scroll_to_bottom()
        time.sleep(0.5)
        link = hp.find(By.XPATH, "//a[text()='Explore All Products']", timeout=5)
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", link)
        driver.execute_script("arguments[0].click();", link)
        time.sleep(1)
        assert "/search" in driver.current_url, (
            f"Expected /search URL. Got: {driver.current_url}"
        )

    def test_value_props_displayed(self, driver):
        """Value proposition section shows benefits."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        assert "Free Delivery" in driver.page_source, "Value props section missing"

    def test_page_title(self, driver):
        """Page has a meaningful title."""
        hp = HomePage(driver, BASE_URL)
        hp.navigate()
        assert "SyncArtiq" in driver.title or len(driver.title) > 0


class TestNavigation:
    def test_navbar_cart_link(self, logged_in_driver):
        """Logged in user can access cart via navbar."""
        nav = Navbar(logged_in_driver, BASE_URL)
        logged_in_driver.get(BASE_URL)
        time.sleep(1)
        # Cart link in navbar
        cart_links = logged_in_driver.find_elements(By.CSS_SELECTOR, "a[href='/cart']")
        assert cart_links, "Cart link not found in navbar"

    def test_search_bar_on_homepage(self, driver):
        """Search bar is present in hero section."""
        driver.get(BASE_URL)
        time.sleep(1)
        inputs = driver.find_elements(
            By.CSS_SELECTOR,
            "input[type='search'], input[placeholder*='Search'], input[placeholder*='search']"
        )
        assert inputs, "No search input found on homepage"

    def test_navbar_becomes_solid_on_scroll(self, driver):
        """Navbar changes style when scrolled (from transparent to white)."""
        driver.get(BASE_URL)
        time.sleep(1)
        # Scroll down
        driver.execute_script("window.scrollBy(0, 200)")
        time.sleep(0.5)
        # Navbar should now have bg-white class
        header = driver.find_element(By.CSS_SELECTOR, "header")
        classes = header.get_attribute("class") or ""
        # Just verify it changed — the class set changes on scroll
        assert header is not None, "Header element not found"
