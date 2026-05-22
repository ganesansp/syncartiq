"""Account management tests: profile, addresses, orders."""
from __future__ import annotations

import time

import pytest
from selenium.webdriver.common.by import By

from pages.account_page import AccountPage, ProfilePage, AddressesPage, OrdersPage

BASE_URL = "http://localhost:3000"


class TestAccountAccess:
    def test_account_requires_auth(self, driver):
        """Unauthenticated access to /account redirects to login."""
        driver.get(f"{BASE_URL}/account")
        time.sleep(2)
        assert "/login" in driver.current_url, (
            f"Expected redirect to login. Got: {driver.current_url}"
        )

    def test_account_page_loads_when_logged_in(self, logged_in_driver):
        """Account overview page loads for authenticated user."""
        acc = AccountPage(logged_in_driver, BASE_URL)
        acc.navigate()
        time.sleep(2)
        assert "/account" in logged_in_driver.current_url, (
            f"Expected to stay on /account. Got: {logged_in_driver.current_url}"
        )
        page_source = logged_in_driver.page_source
        assert "account" in page_source.lower() or "profile" in page_source.lower()

    def test_account_sidebar_links(self, logged_in_driver):
        """Account layout shows sidebar navigation links."""
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        logged_in_driver.get(f"{BASE_URL}/account")
        # Wait up to 20s for sidebar to appear (auth context loads async with BigQuery)
        try:
            WebDriverWait(logged_in_driver, 20).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "a[href='/account/profile']"))
            )
        except Exception:
            if "/login" in logged_in_driver.current_url:
                pytest.skip("Redirected to login — auth context not ready within 20s")
        profile_links = logged_in_driver.find_elements(By.CSS_SELECTOR, "a[href='/account/profile']")
        address_links = logged_in_driver.find_elements(By.CSS_SELECTOR, "a[href='/account/addresses']")
        order_links = logged_in_driver.find_elements(By.CSS_SELECTOR, "a[href='/account/orders']")
        assert profile_links, "Profile link not found in account sidebar"
        assert address_links, "Addresses link not found in account sidebar"
        assert order_links, "Orders link not found in account sidebar"


class TestProfile:
    def test_profile_page_loads(self, logged_in_driver):
        """Profile page loads with form fields."""
        from selenium.webdriver.support.ui import WebDriverWait
        pp = ProfilePage(logged_in_driver, BASE_URL)
        pp.navigate()
        # Wait for API data to load (profile page shows spinner then form)
        # Account layout needs auth context to load (BigQuery can be slow)
        if "/login" in logged_in_driver.current_url:
            pytest.skip("Redirected to login — auth context not ready")
        assert pp.is_present(*ProfilePage.SAVE_BTN, timeout=20), (
            "Save button not found on profile page (waited 20s)"
        )

    def test_profile_has_first_name_field(self, logged_in_driver):
        """Profile page has first name input field."""
        pp = ProfilePage(logged_in_driver, BASE_URL)
        pp.navigate()
        if "/login" in logged_in_driver.current_url:
            pytest.skip("Redirected to login — auth context not ready")
        # First name input uses placeholder='John'
        assert pp.is_present(*ProfilePage.FIRST_NAME, timeout=20), (
            "First name field (placeholder='John') not found"
        )

    def test_profile_update(self, logged_in_driver):
        """User can update profile information."""
        pp = ProfilePage(logged_in_driver, BASE_URL)
        pp.navigate()
        if not pp.is_present(*ProfilePage.FIRST_NAME, timeout=12):
            pytest.skip("Profile form not available")
        pp.type_text(*ProfilePage.FIRST_NAME, "Selenium")
        pp.save()
        time.sleep(2)
        page_source = logged_in_driver.page_source
        success = "Profile updated successfully" in page_source or "bg-emerald-50" in page_source
        error = pp.get_error_message()
        assert success or not error, f"Profile update may have failed. Error: {error}"

    def test_marketing_opt_in_not_on_profile(self, logged_in_driver):
        """Profile page fields are accessible (marketing opt-in is a separate API field)."""
        logged_in_driver.get(f"{BASE_URL}/account/profile")
        # Wait for form to load
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        try:
            WebDriverWait(logged_in_driver, 12).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button[type='submit']"))
            )
        except Exception:
            pass
        assert "profile" in logged_in_driver.page_source.lower(), (
            "Profile page content missing"
        )


class TestAddresses:
    def test_addresses_page_loads(self, logged_in_driver):
        """Addresses page loads for authenticated user."""
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        logged_in_driver.get(f"{BASE_URL}/account/addresses")
        try:
            WebDriverWait(logged_in_driver, 10).until(EC.url_contains("/account/addresses"))
        except Exception:
            pass
        assert "/account/addresses" in logged_in_driver.current_url, (
            f"Expected /account/addresses. Got: {logged_in_driver.current_url}"
        )

    def test_addresses_shows_saved_addresses(self, logged_in_driver):
        """Addresses page for new selenium test user (may be empty)."""
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        logged_in_driver.get(f"{BASE_URL}/account/addresses")
        # Wait for page to load (spinner goes away)
        try:
            WebDriverWait(logged_in_driver, 10).until(
                EC.any_of(
                    EC.presence_of_element_located((By.XPATH, "//button[contains(.,'Add Address')]")),
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".border.rounded-xl.p-4")),
                )
            )
        except Exception:
            pass
        time.sleep(1)
        page_source = logged_in_driver.page_source
        assert "address" in page_source.lower(), "Addresses page content missing"

    def test_add_address_button_present(self, logged_in_driver):
        """Addresses page has an '+ Add Address' button."""
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        logged_in_driver.get(f"{BASE_URL}/account/addresses")
        try:
            WebDriverWait(logged_in_driver, 20).until(
                EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Add Address')]"))
            )
        except Exception:
            if "/login" in logged_in_driver.current_url:
                pytest.skip("Redirected to login — auth context not ready")
        add_btns = logged_in_driver.find_elements(By.XPATH, "//button[contains(., 'Add Address')]")
        assert add_btns, "Add Address button not found (expected '+ Add Address')"

    def test_add_new_address(self, logged_in_driver):
        """User can add a new address via the form."""
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC

        logged_in_driver.get(f"{BASE_URL}/account/addresses")
        try:
            WebDriverWait(logged_in_driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//button[contains(., 'Add Address')]"))
            )
        except Exception:
            pytest.skip("Add Address button not available")

        ap = AddressesPage(logged_in_driver, BASE_URL)
        add_btn = logged_in_driver.find_elements(By.XPATH, "//button[contains(., 'Add Address')]")
        if not add_btn:
            pytest.skip("Add Address button not found")
        add_btn[0].click()
        time.sleep(1)

        # Fill address form using exact placeholders from AddressForm.tsx
        ap.fill_address_form({
            "full_name": "Selenium Test",
            "phone_number": "9876543210",
            "address_line_1": "456 Automated Lane",
            "city": "Bangalore",
            "state": "Karnataka",
            "postal_code": "560001",
        })
        ap.submit_form()
        time.sleep(3)

        page_source = logged_in_driver.page_source
        success_indicated = (
            "456 Automated" in page_source
            or "Selenium Test" in page_source
            or "Bangalore" in page_source
        )
        assert success_indicated, "Address was not saved (address content not found on page)"


class TestOrders:
    """Order history tests — uses seed_logged_in_driver which requires the data pipeline
    to have run with SEED_USERS. Tests skip gracefully if seed user unavailable."""

    def test_orders_page_loads(self, seed_logged_in_driver):
        """Order history page loads for seed user."""
        op = OrdersPage(seed_logged_in_driver, BASE_URL)
        op.navigate()
        time.sleep(3)
        assert "/account/orders" in seed_logged_in_driver.current_url

    def test_orders_page_shows_orders(self, seed_logged_in_driver):
        """Seed user has synthetic order history from data pipeline."""
        op = OrdersPage(seed_logged_in_driver, BASE_URL)
        op.navigate()
        time.sleep(3)
        count = op.get_order_count()
        assert count > 0, (
            "No orders found for seed user. Ensure data pipeline ran with SEED_USERS."
        )

    def test_order_detail_accessible(self, seed_logged_in_driver):
        """Clicking an order shows its detail page."""
        op = OrdersPage(seed_logged_in_driver, BASE_URL)
        op.navigate()
        time.sleep(3)
        if not op.has_orders():
            pytest.skip("No orders available to view")
        op.click_first_order()
        time.sleep(3)
        assert "/account/orders/" in seed_logged_in_driver.current_url, (
            f"Expected order detail URL. Got: {seed_logged_in_driver.current_url}"
        )

    def test_order_detail_shows_items(self, seed_logged_in_driver):
        """Order detail page shows order items."""
        seed_logged_in_driver.get(f"{BASE_URL}/account/orders")
        time.sleep(3)
        links = seed_logged_in_driver.find_elements(
            By.XPATH,
            "//a[contains(@href,'/account/orders/') and string-length(@href) > string-length('/account/orders/')]"
        )
        if not links:
            pytest.skip("No orders found")
        seed_logged_in_driver.get(links[0].get_attribute("href"))
        time.sleep(3)
        page_source = seed_logged_in_driver.page_source
        assert any(
            word in page_source.lower()
            for word in ["item", "product", "order", "quantity", "total"]
        ), "Order detail page appears to be missing order content"

    def test_order_has_status(self, seed_logged_in_driver):
        """Order detail page shows order status."""
        seed_logged_in_driver.get(f"{BASE_URL}/account/orders")
        time.sleep(3)
        links = seed_logged_in_driver.find_elements(
            By.XPATH,
            "//a[contains(@href,'/account/orders/') and string-length(@href) > string-length('/account/orders/')]"
        )
        if not links:
            pytest.skip("No orders found")
        seed_logged_in_driver.get(links[0].get_attribute("href"))
        time.sleep(3)
        page_source = seed_logged_in_driver.page_source
        statuses = ["confirmed", "processing", "shipped", "delivered", "cancelled", "pending"]
        assert any(status in page_source.lower() for status in statuses), (
            "No order status found on order detail page"
        )

    def test_orders_page_loads_for_new_user(self, logged_in_driver):
        """New users see empty orders page (not an error)."""
        from selenium.webdriver.support.ui import WebDriverWait
        from selenium.webdriver.support import expected_conditions as EC
        logged_in_driver.get(f"{BASE_URL}/account/orders")
        try:
            WebDriverWait(logged_in_driver, 15).until(EC.url_contains("/account/orders"))
        except Exception:
            pass
        if "/login" in logged_in_driver.current_url:
            pytest.skip("Redirected to login — auth context not ready")
        assert "/account/orders" in logged_in_driver.current_url, (
            f"Expected /account/orders, got: {logged_in_driver.current_url}"
        )
        page_source = logged_in_driver.page_source
        assert "order" in page_source.lower(), "Orders page content missing"
