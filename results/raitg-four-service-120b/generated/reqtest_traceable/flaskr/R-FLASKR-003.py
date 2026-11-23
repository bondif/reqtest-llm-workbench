import uuid
import urllib.parse

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
REGISTER_ENDPOINT = f"{BASE_URL}/auth/register"
TIMEOUT = 20  # seconds


def test_register_creates_user_and_redirects_to_login():
    """
    Verify that POST /auth/register with a unique username and a non‑empty password
    creates a new user (hashed password handling is internal) and redirects to /auth/login.
    """
    # Unique test data
    username = f"testuser_{uuid.uuid4().hex}"
    password = "Secret123!"

    payload = {"username": username, "password": password}

    # Perform the request without following redirects to inspect the raw response
    response = requests.post(
        REGISTER_ENDPOINT,
        json=payload,
        timeout=TIMEOUT,
        allow_redirects=False,
    )

    # The service should respond with a redirect (3xx) to the login page.
    # Requirement explicitly states a redirect, so we assert on the status code range.
    assert 300 <= response.status_code < 400, (
        f"Expected a redirect (3xx) status code, got {response.status_code}"
    )

    # The Location header must point to the login endpoint.
    location = response.headers.get("Location")
    assert location, "Redirect response missing 'Location' header"

    # Resolve relative URLs against the base URL for robust comparison
    resolved_location = urllib.parse.urljoin(response.url, location)
    parsed = urllib.parse.urlparse(resolved_location)
    assert parsed.path == "/auth/login", (
        f"Redirect should point to '/auth/login', got '{parsed.path}'"
    )

    # NOTE: The requirement mentions that the password should be stored hashed.
    # This is an internal implementation detail not observable via the API,
    # so we cannot assert it directly here. If the service exposed a way to
    # retrieve the stored password hash, an additional assertion could be added.
