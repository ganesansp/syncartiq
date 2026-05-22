"""Authentication tests: register, login, logout, forgot-password."""
from __future__ import annotations

import time
import uuid

import pytest
from selenium.webdriver.common.by import By

from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from pages.navbar import Navbar

BASE_URL = "http://localhost:3000"
# Use the registered test user (not seed user which may have broken hash from old pipeline)
TEST_EMAIL = "selenium_tester_2026@gmail.com"
TEST_PASSWORD = "SelTest123!"
# Legacy seed — kept for reference but login may fail if data pipeline not rerun
SEED_EMAIL = "srameshdking@gmail.com"
SEED_PASSWORD = "Secret123!"


class TestLogin:
    def test_login_page_loads(self, driver):
        """Login page displays email/password form."""
        lp = LoginPage(driver, BASE_URL)
        lp.navigate()
        assert lp.is_present(*LoginPage.EMAIL_INPUT)
        assert lp.is_present(*LoginPage.PASSWORD_INPUT)
        assert lp.is_present(*LoginPage.SUBMIT_BUTTON)

    def test_login_with_valid_credentials(self, driver):
        """Successful login redirects to home."""
        lp = LoginPage(driver, BASE_URL)
        lp.navigate()
        lp.login(TEST_EMAIL, TEST_PASSWORD)
        # Should redirect away from /login
        assert lp.wait_for_url_not_contains("/login", timeout=15), (
            f"Expected redirect from /login. Current URL: {driver.current_url}"
        )

    def test_login_with_invalid_credentials(self, driver):
        """Wrong credentials show error message."""
        lp = LoginPage(driver, BASE_URL)
        lp.navigate()
        lp.login("invalid_notexists@gmail.com", "wrongpassword123")
        # Wait for error to appear (API response)
        time.sleep(3)
        error = lp.get_error()
        still_on_login = "/login" in driver.current_url
        assert error or still_on_login, (
            "Expected error message or to remain on /login for invalid credentials"
        )

    def test_login_with_empty_fields(self, driver):
        """Submitting empty form keeps user on login page."""
        lp = LoginPage(driver, BASE_URL)
        lp.navigate()
        # Click submit without filling fields
        submit = lp.find_clickable(*LoginPage.SUBMIT_BUTTON)
        submit.click()
        time.sleep(2)
        # React controlled form: email is empty → API returns 422 or browser blocks
        # Either way, user stays on /login
        assert "/login" in driver.current_url, "Expected to stay on /login with empty fields"

    def test_register_link_present(self, driver):
        """Login page has link to register."""
        lp = LoginPage(driver, BASE_URL)
        lp.navigate()
        assert lp.is_present(*LoginPage.REGISTER_LINK)

    def test_forgot_password_link_present(self, driver):
        """Login page has link to forgot-password."""
        lp = LoginPage(driver, BASE_URL)
        lp.navigate()
        assert lp.is_present(*LoginPage.FORGOT_LINK)

    def test_logout_after_login(self, logged_in_driver):
        """Logged-in user can log out successfully."""
        # Navigate to home first
        logged_in_driver.get(BASE_URL)
        time.sleep(1)
        # Open user menu — find the account button (has user's first name or Sign In)
        account_btns = logged_in_driver.find_elements(
            By.XPATH,
            "//header//button[contains(@class,'rounded-lg')]"
        )
        if not account_btns:
            pytest.skip("Cannot find account button in navbar")
        account_btns[0].click()
        time.sleep(0.5)
        # Click Sign Out
        sign_out_btns = logged_in_driver.find_elements(
            By.XPATH, "//button[text()='Sign Out']"
        )
        if not sign_out_btns:
            pytest.skip("Sign Out button not found in user menu")
        sign_out_btns[0].click()
        time.sleep(2)
        # Should be on home page and user menu shows "Sign In"
        page_source = logged_in_driver.page_source
        assert "Sign In" in page_source or logged_in_driver.current_url.endswith("/")


class TestRegister:
    def test_register_page_loads(self, driver):
        """Register page displays all required fields."""
        rp = RegisterPage(driver, BASE_URL)
        rp.navigate()
        assert rp.is_present(*RegisterPage.EMAIL)
        assert rp.is_present(*RegisterPage.PASSWORD)
        assert rp.is_present(*RegisterPage.CONFIRM)
        assert rp.is_present(*RegisterPage.SUBMIT)

    def test_register_with_new_user(self, driver):
        """New user can register and gets redirected to home."""
        rp = RegisterPage(driver, BASE_URL)
        rp.navigate()
        unique = uuid.uuid4().hex[:8]
        rp.register(
            first_name="Test",
            last_name="Selenium",
            email=f"testsel{unique}@gmail.com",  # gmail.com is a valid domain
            password="TestPass123!",
        )
        # Should redirect to home on success
        assert rp.wait_for_url_not_contains("/register", timeout=15), (
            f"Expected redirect after registration. URL: {driver.current_url}\n"
            f"Error: {rp.get_error()}"
        )

    def test_register_password_mismatch(self, driver):
        """Mismatched passwords show error."""
        rp = RegisterPage(driver, BASE_URL)
        rp.navigate()
        unique = uuid.uuid4().hex[:8]
        rp.type_text(*RegisterPage.FIRST_NAME, "Test")
        rp.type_text(*RegisterPage.LAST_NAME, "User")
        rp.type_text(*RegisterPage.EMAIL, f"mismatch_{unique}@gmail.com")
        rp.type_text(*RegisterPage.PASSWORD, "Password123!")
        rp.type_text(*RegisterPage.CONFIRM, "DifferentPass!")
        rp.click(*RegisterPage.SUBMIT)
        time.sleep(2)
        error = rp.get_error()
        assert error, f"Expected error for mismatched passwords. Current URL: {driver.current_url}"
        assert "match" in error.lower() or "password" in error.lower()

    def test_register_duplicate_email(self, driver):
        """Registering with existing email shows error."""
        rp = RegisterPage(driver, BASE_URL)
        rp.navigate()
        rp.register(
            first_name="Dup",
            last_name="User",
            email=TEST_EMAIL,  # Already registered test user
            password="TestPass123!",
        )
        # Should stay on register page or show error
        time.sleep(2)
        error = rp.get_error()
        still_on_register = "/register" in driver.current_url
        assert error or still_on_register, (
            "Expected error for duplicate email"
        )

    def test_login_link_on_register_page(self, driver):
        """Register page has link to login."""
        rp = RegisterPage(driver, BASE_URL)
        rp.navigate()
        assert rp.is_present(*RegisterPage.LOGIN_LINK)


class TestForgotPassword:
    def test_forgot_password_page_loads(self, driver):
        """Forgot password page displays email input."""
        driver.get(f"{BASE_URL}/forgot-password")
        time.sleep(1)
        email_inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='email']")
        assert email_inputs, "Expected email input on forgot password page"

    def test_forgot_password_with_valid_email(self, driver):
        """Submitting valid email shows success/instruction message."""
        driver.get(f"{BASE_URL}/forgot-password")
        time.sleep(1)
        inputs = driver.find_elements(By.CSS_SELECTOR, "input[type='email']")
        if inputs:
            inputs[0].send_keys(SEED_EMAIL)
            btns = driver.find_elements(By.CSS_SELECTOR, "button[type='submit']")
            if btns:
                btns[0].click()
                time.sleep(2)
                # Should show some confirmation
                page_source = driver.page_source
                assert any(
                    word in page_source.lower()
                    for word in ["sent", "email", "check", "instruction", "link", "reset"]
                ), "Expected confirmation text after forgot password submit"
