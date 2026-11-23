import re
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _get_register_page():
    """Fetch the /auth/register page, asserting a successful 2xx response."""
    url = f"{BASE_URL}/auth/register"
    response = requests.get(url, timeout=TIMEOUT)
    # Accept any documented success code; here we accept any 2xx status.
    assert 200 <= response.status_code < 300, f"Unexpected status code {response.status_code}"
    return response.text


def test_register_page_contains_username_input():
    """The /auth/register page must contain an input field named 'username'."""
    html = _get_register_page()
    # Look for an <input> element with name="username" (case‑insensitive attribute order)
    pattern = re.compile(r'<input[^>]*\bname\s*=\s*["\']username["\']', re.IGNORECASE)
    assert pattern.search(html), "Missing <input> with name='username' in /auth/register page"


def test_register_page_contains_password_input():
    """The /auth/register page must contain an input field named 'password'."""
    html = _get_register_page()
    pattern = re.compile(r'<input[^>]*\bname\s*=\s*["\']password["\']', re.IGNORECASE)
    assert pattern.search(html), "Missing <input> with name='password' in /auth/register page"
