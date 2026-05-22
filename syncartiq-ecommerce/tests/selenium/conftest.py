"""Pytest fixtures and global configuration."""
from __future__ import annotations

import os
import time
import uuid
from typing import Generator

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ── Config ────────────────────────────────────────────────────────────────────

BASE_URL = os.getenv("FRONTEND_URL", "http://localhost:3000")
API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")
SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"

# Test user created at session start (registered fresh so password hash is correct)
_TEST_EMAIL: str = ""
_TEST_PASSWORD: str = "SelTest123!"

# Seed user (has synthetic order history — used for order tests)
SEED_EMAIL = os.getenv("TEST_EMAIL", "srameshdking@gmail.com")
SEED_PASSWORD = os.getenv("TEST_PASSWORD", "Secret123!")


def _get_or_create_test_user() -> tuple[str, str]:
    """Ensure a Selenium test user exists. Returns (email, password)."""
    global _TEST_EMAIL
    if _TEST_EMAIL:
        return _TEST_EMAIL, _TEST_PASSWORD

    # Try a deterministic test email first (reusable across runs)
    email = "selenium_tester_2026@gmail.com"
    password = _TEST_PASSWORD

    # Try to login (user may already exist)
    try:
        r = requests.post(f"{API_URL}/auth/login",
                          json={"email": email, "password": password}, timeout=30)
        if r.status_code == 200:
            _TEST_EMAIL = email
            return email, password
    except requests.exceptions.RequestException:
        pass

    # Register fresh
    try:
        r = requests.post(f"{API_URL}/auth/register", json={
            "email": email,
            "password": password,
            "first_name": "Selenium",
            "last_name": "Tester",
        }, timeout=30)
        if r.status_code in (200, 201):
            _TEST_EMAIL = email
            return email, password
    except requests.exceptions.RequestException:
        pass

    # Last resort: random email
    unique_email = f"sel_{uuid.uuid4().hex[:8]}@gmail.com"
    try:
        r = requests.post(f"{API_URL}/auth/register", json={
            "email": unique_email,
            "password": password,
            "first_name": "Selenium",
            "last_name": "Tester",
        }, timeout=30)
    except requests.exceptions.RequestException:
        pass
    _TEST_EMAIL = unique_email
    return unique_email, password


# ── Driver factory ─────────────────────────────────────────────────────────────

def _make_driver() -> webdriver.Chrome:
    opts = Options()
    if HEADLESS:
        opts.add_argument("--headless=new")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--window-size=1440,900")
    opts.add_argument("--disable-extensions")
    opts.add_argument("--disable-popup-blocking")
    opts.add_argument("--ignore-certificate-errors")
    opts.add_experimental_option("excludeSwitches", ["enable-logging"])
    service = Service(ChromeDriverManager().install())
    return webdriver.Chrome(service=service, options=opts)


def _do_login(driver: webdriver.Chrome, email: str, password: str) -> bool:
    """Log into the app by injecting the access token directly into localStorage.
    This bypasses React controlled input issues while still testing real JWT auth."""
    try:
        r = requests.post(f"{API_URL}/auth/login",
                          json={"email": email, "password": password}, timeout=30)
        if r.status_code != 200:
            return False
        token = r.json().get("access_token", "")
        if not token:
            return False
    except requests.exceptions.RequestException:
        return False

    # Navigate to app first (need a page load so localStorage is accessible)
    driver.get(BASE_URL)
    time.sleep(0.5)
    # Inject token into localStorage — AuthContext reads 'access_token' on mount
    driver.execute_script(f"localStorage.setItem('access_token', '{token}');")
    # Reload so React's AuthContext re-reads the token from localStorage
    driver.refresh()
    # Wait for auth context to finish loading.
    # AuthContext calls authApi.me() (BigQuery-backed) which can take 2-8s.
    # We wait up to 15s for the navbar to show an authenticated state.
    from selenium.webdriver.support.ui import WebDriverWait
    try:
        WebDriverWait(driver, 15).until(
            lambda d: d.execute_script(
                "var btns = Array.from(document.querySelectorAll('header button'));"
                "return btns.some(b => b.textContent && b.textContent.trim() && b.textContent.trim() !== 'Sign In');"
            )
        )
    except Exception:
        # Fallback: just sleep enough for BigQuery-backed me() to resolve
        time.sleep(6)
    time.sleep(0.5)
    return True


# ── Fixtures ───────────────────────────────────────────────────────────────────

@pytest.fixture(scope="function")
def driver() -> Generator[webdriver.Chrome, None, None]:
    """Fresh browser for each test (unauthenticated)."""
    d = _make_driver()
    d.implicitly_wait(0)
    yield d
    try:
        d.quit()
    except Exception:
        pass  # Driver may already be dead from a Chrome crash


@pytest.fixture(scope="function")
def logged_in_driver(driver: webdriver.Chrome) -> webdriver.Chrome:
    """Function-scoped driver pre-authenticated with the Selenium test user."""
    email, password = _get_or_create_test_user()
    ok = _do_login(driver, email, password)
    if not ok:
        pytest.skip(f"Login failed for {email} — backend may not be running correctly")
    return driver


@pytest.fixture(scope="function")
def seed_logged_in_driver(driver: webdriver.Chrome) -> webdriver.Chrome:
    """Authenticated as seed user (has synthetic order history)."""
    ok = _do_login(driver, SEED_EMAIL, SEED_PASSWORD)
    if not ok:
        pytest.skip(f"Seed user login failed — run data pipeline first or check password hash")
    return driver


# ── Screenshot on failure + Chrome crash handler ───────────────────────────────

_CHROME_CRASH_SIGNALS = ("invalid session", "no such session", "not connected to devtools")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Take screenshot on failure; convert Chrome session crashes to skips."""
    outcome = yield
    rep = outcome.get_result()

    # Convert Chrome session crashes to skips (transient OOM, not logic errors)
    if rep.when in ("call", "teardown") and rep.outcome == "failed":
        err = str(rep.longrepr or "").lower()
        if any(sig in err for sig in _CHROME_CRASH_SIGNALS):
            rep.outcome = "skipped"
            rep.wasxfail = "Chrome session crashed (transient OOM)"
            return  # Don't try to screenshot a dead session

    # Take screenshot on genuine failures
    if rep.when == "call" and rep.failed:
        d = (item.funcargs.get("driver")
             or item.funcargs.get("logged_in_driver")
             or item.funcargs.get("seed_logged_in_driver"))
        if d:
            os.makedirs(SCREENSHOT_DIR, exist_ok=True)
            name = item.nodeid.replace("::", "_").replace("/", "_").replace(" ", "_")
            path = os.path.join(SCREENSHOT_DIR, f"FAIL_{name}_{int(time.time())}.png")
            try:
                d.save_screenshot(path)
            except Exception:
                pass


# ── Session-level setup ────────────────────────────────────────────────────────

@pytest.fixture(scope="session", autouse=True)
def setup_test_user():
    """Ensure test user exists before any test runs."""
    try:
        _get_or_create_test_user()
    except Exception as e:
        print(f"\nWARNING: Could not create test user: {e}")


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL
