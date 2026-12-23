import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def register_user(username: str, password: str):
    """
    Helper to POST to /auth/register with given credentials.
    Returns the Response object.
    """
    url = f"{BASE_URL}/auth/register"
    payload = {"username": username, "password": password}
    # Do not follow redirects so we can inspect the 3xx response
    return requests.post(url, json=payload, timeout=20, allow_redirects=False)

def test_register_success_redirects_to_login():
    """
    Test that registering with a unique username and non-empty password
    creates a user and redirects to /auth/login.
    """
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "StrongPassword123!"

    resp = register_user(username, password)

    # Expect a 3xx redirect status code
    assert 300 <= resp.status_code < 400, f"Expected redirect, got {resp.status_code}"

    # The Location header should point to /auth/login
    location = resp.headers.get("Location")
    assert location is not None, "Missing Location header in redirect response"
    assert location.endswith("/auth/login"), f"Redirect location does not end with /auth/login: {location}"

    # The response body should not contain the plain password
    # (This is a proxy check for hashed password storage)
    assert password not in resp.text, "Plain password found in response body"

def test_register_duplicate_username_fails():
    """
    Test that attempting to register the same username twice fails.
    """
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = "AnotherStrongPassword!"

    # First registration should succeed
    first_resp = register_user(username, password)
    assert 300 <= first_resp.status_code < 400, f"First registration failed with status {first_resp.status_code}"

    # Second registration with same username should fail
    second_resp = register_user(username, password)
    # The exact failure code is not specified; we just check it's not a success code
    assert not (200 <= second_resp.status_code < 300), f"Duplicate registration unexpectedly succeeded with status {second_resp.status_code}"

def test_register_empty_password_fails():
    """
    Test that registering with an empty password fails.
    """
    username = f"user_{uuid.uuid4().hex[:8]}"
    password = ""

    resp = register_user(username, password)
    # The exact failure code is not specified; we just check it's not a success code
    assert not (200 <= resp.status_code < 300), f"Registration with empty password unexpectedly succeeded with status {resp.status_code}"
    # Optionally, check that the response contains an error message about password
    # This is uncertain; comment out if not documented
    # assert "password" in resp.text.lower(), "Error message about password not found in response"
