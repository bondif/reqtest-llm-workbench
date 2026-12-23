import re

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_register_page_contains_username_and_password_fields():
    url = f"{BASE_URL}/auth/register"
    response = requests.get(url, timeout=20)

    # The OpenAPI specification does not document this endpoint, so we cannot rely on a specific
    # status code. We assume that a successful page load should return 200 OK.
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"

    content = response.text

    # Verify that an input field named 'username' exists in the page.
    assert re.search(
        r'<input[^>]*name\s*=\s*["\']username["\']',
        content,
        re.IGNORECASE,
    ), "Missing input field with name='username' in /auth/register page"

    # Verify that an input field named 'password' exists in the page.
    assert re.search(
        r'<input[^>]*name\s*=\s*["\']password["\']',
        content,
        re.IGNORECASE,
    ), "Missing input field with name='password' in /auth/register page"
