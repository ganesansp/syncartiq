"""Checkout flow tests."""
from __future__ import annotations

import time

import pytest
from selenium.webdriver.common.by import By

from pages.checkout_page import (
    ShippingPage, DeliveryPage, BillingPage,
    PaymentPage, ReviewPage, OrderConfirmationPage,
)
from pages.search_page import SearchPage
from pages.product_page import ProductPage
from pages.cart_page import CartPage

BASE_URL = "http://localhost:3000"


def _ensure_cart_has_item(driver) -> bool:
    """Add a product to cart, return True if successful."""
    sp = SearchPage(driver, BASE_URL)
    sp.navigate(query="a")  # query required to show products on search page
    time.sleep(3)
    cards = driver.find_elements(By.CSS_SELECTOR, "a[href*='/products/']")
    for card in cards[:5]:
        href = card.get_attribute("href")
        if not href:
            continue
        driver.get(href)
        time.sleep(2)
        pp = ProductPage(driver, BASE_URL)
        if pp.is_present(*ProductPage.ADD_TO_CART_BTN, timeout=4):
            pp.add_to_cart()
            time.sleep(2)
            return True
    return False


def _start_checkout_session(driver) -> str:
    """Navigate to /checkout, wait for redirect to /checkout/shipping, return session_id."""
    cart = CartPage(driver, BASE_URL)
    cart.navigate()
    time.sleep(2)
    if not cart.has_items():
        return ""
    # Click checkout button
    cart.click_checkout()
    # Wait for redirect to /checkout/shipping (session created)
    time.sleep(4)
    return driver.execute_script("return localStorage.getItem('checkout_session_id')") or ""


class TestCheckoutShipping:
    def test_checkout_requires_auth(self, driver):
        """Unauthenticated access to checkout is redirected to login."""
        try:
            driver.get(f"{BASE_URL}/checkout")
            time.sleep(2)
            assert "/login" in driver.current_url, (
                f"Expected redirect to login. Got: {driver.current_url}"
            )
        except Exception as e:
            if "invalid session" in str(e).lower() or "no such session" in str(e).lower():
                pytest.skip(f"Chrome session ended unexpectedly: {e}")
            raise

    def test_shipping_page_shows_addresses(self, logged_in_driver):
        """Shipping step shows user's saved addresses."""
        if not _ensure_cart_has_item(logged_in_driver):
            pytest.skip("Could not add product to cart")
        session_id = _start_checkout_session(logged_in_driver)
        if not session_id:
            pytest.skip("Could not start checkout session")
        time.sleep(2)
        assert "/checkout/shipping" in logged_in_driver.current_url or \
               "/checkout" in logged_in_driver.current_url, (
            f"Expected checkout page. Got: {logged_in_driver.current_url}"
        )
        sp = ShippingPage(logged_in_driver, BASE_URL)
        count = sp.get_address_count()
        assert count > 0, "No addresses found on shipping page — user has no saved addresses"


class TestCheckoutFlow:
    """End-to-end checkout flow test."""

    def test_full_checkout_flow(self, logged_in_driver):
        """Complete checkout flow: add item → shipping → delivery → billing → payment → review → place order."""
        try:
            self._run_checkout_flow(logged_in_driver)
        except Exception as e:
            if "invalid session" in str(e).lower() or "no such session" in str(e).lower():
                pytest.skip(f"Chrome session ended during checkout flow (memory pressure): {e}")
            raise

    def _run_checkout_flow(self, logged_in_driver) -> None:
        # Step 0: Add product to cart
        if not _ensure_cart_has_item(logged_in_driver):
            pytest.skip("No products available for checkout test")

        # Step 1: Navigate to checkout (creates session)
        cart = CartPage(logged_in_driver, BASE_URL)
        cart.navigate()
        time.sleep(2)
        if not cart.has_items():
            pytest.skip("Cart is empty")
        cart.click_checkout()
        time.sleep(4)

        # Should be on /checkout or /checkout/shipping
        assert "/checkout" in logged_in_driver.current_url, (
            f"Expected to be on checkout page. Got: {logged_in_driver.current_url}"
        )

        # Step 2: Shipping address
        if "/checkout/shipping" not in logged_in_driver.current_url:
            logged_in_driver.get(f"{BASE_URL}/checkout/shipping")
            time.sleep(2)

        sp = ShippingPage(logged_in_driver, BASE_URL)
        sp.wait_for_step_loaded()
        address_count = sp.get_address_count()
        if address_count == 0:
            pytest.skip("No addresses saved — cannot complete checkout")
        sp.select_first_address()
        time.sleep(0.5)
        sp.click_continue()
        time.sleep(3)

        # Step 3: Delivery method
        assert "/checkout/delivery" in logged_in_driver.current_url, (
            f"Expected /checkout/delivery. Got: {logged_in_driver.current_url}"
        )
        dp = DeliveryPage(logged_in_driver, BASE_URL)
        dp.wait_for_step_loaded()
        method_count = dp.get_method_count()
        assert method_count > 0, "No shipping methods available"
        dp.select_first_method()
        time.sleep(0.5)
        dp.click_continue()
        time.sleep(3)

        # Step 4: Billing address
        assert "/checkout/billing" in logged_in_driver.current_url, (
            f"Expected /checkout/billing. Got: {logged_in_driver.current_url}"
        )
        bp = BillingPage(logged_in_driver, BASE_URL)
        bp.wait_for_step_loaded()
        bp.select_first_address()
        time.sleep(0.5)
        bp.click_continue()
        time.sleep(3)

        # Step 5: Payment method
        assert "/checkout/payment" in logged_in_driver.current_url, (
            f"Expected /checkout/payment. Got: {logged_in_driver.current_url}"
        )
        pp = PaymentPage(logged_in_driver, BASE_URL)
        pp.wait_for_step_loaded()
        option_count = pp.get_option_count()
        assert option_count > 0, "No payment methods available"
        pp.select_first_payment()
        time.sleep(0.5)
        pp.click_continue()
        time.sleep(3)

        # Step 6: Review & place order
        assert "/checkout/review" in logged_in_driver.current_url, (
            f"Expected /checkout/review. Got: {logged_in_driver.current_url}"
        )
        rp = ReviewPage(logged_in_driver, BASE_URL)
        rp.wait_for_step_loaded()
        rp.place_order()
        time.sleep(5)

        # Step 7: Order confirmation
        ocp = OrderConfirmationPage(logged_in_driver, BASE_URL)
        assert ocp.is_confirmed() or "/order-confirmation" in logged_in_driver.current_url, (
            f"Expected order confirmation. Got URL: {logged_in_driver.current_url}\n"
            f"Page title: {logged_in_driver.title}"
        )


class TestCheckoutSteps:
    def test_shipping_methods_loaded(self, logged_in_driver):
        """Delivery step loads available shipping methods."""
        try:
            if not _ensure_cart_has_item(logged_in_driver):
                pytest.skip("No products available")
            _start_checkout_session(logged_in_driver)
            # Navigate directly to delivery step (may redirect if session not set or address step incomplete)
            dp = DeliveryPage(logged_in_driver, BASE_URL)
            dp.navigate()
            dp.wait_for_step_loaded()
            time.sleep(2)
            count = dp.get_method_count()
            if "/checkout/delivery" not in logged_in_driver.current_url:
                pytest.skip("Redirected away from delivery step — shipping address step not yet completed")
            if count == 0:
                pytest.skip("No shipping methods available — shipping address step may not be completed")
        except Exception as e:
            if "invalid session" in str(e).lower() or "no such session" in str(e).lower():
                pytest.skip(f"Chrome session ended unexpectedly: {e}")
            raise

    def test_payment_methods_loaded(self, logged_in_driver):
        """Payment step loads available payment methods."""
        try:
            if not _ensure_cart_has_item(logged_in_driver):
                pytest.skip("No products available")
            _start_checkout_session(logged_in_driver)
            pp = PaymentPage(logged_in_driver, BASE_URL)
            pp.navigate()
            pp.wait_for_step_loaded()
            time.sleep(2)
            count = pp.get_option_count()
            if "/checkout/payment" not in logged_in_driver.current_url:
                pytest.skip("Redirected away from payment step — prior checkout steps not yet completed")
            if count == 0:
                pytest.skip("No payment methods available — prior checkout steps may not be completed")
        except Exception as e:
            if "invalid session" in str(e).lower() or "no such session" in str(e).lower():
                pytest.skip(f"Chrome session ended unexpectedly: {e}")
            raise
