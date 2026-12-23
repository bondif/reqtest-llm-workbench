import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def session():
    """Return a new requests.Session for each test."""
    return requests.Session()


def test_login_sets_session_and_redirects(session):
    """
    Test that POST /auth/login with valid credentials sets a session cookie
    and redirects to the root path '/'.
    """
    # Unique test data
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    password = "TestPass123!"

    # Attempt to register the user if the endpoint exists.
    # The OpenAPI spec is empty, so we cannot guarantee the presence of /auth/register.
    # If the endpoint is missing, the registration step will be skipped and the test
    # will rely on an existing user with the same credentials.
    try:
        reg_resp = session.post(
            f"{BASE_URL}/auth/register",
            json={"username": username, "password": password},
            timeout=20,
        )
        # Accept any documented 2xx success code
        assert 200 <= reg_resp.status_code < 300, (
            f"Registration failed with status {reg_resp.status_code}"
        )
    except requests.exceptions.RequestException:
        # Registration endpoint not available; proceed with existing user
        pass

    # Perform login
    login_resp = session.post(
        f"{BASE_URL}/auth/login",
        json={"username": username, "password": password},
        timeout=20,
        allow_redirects=False,
    )

    # Assert that the response is a redirect (any 3xx status code)
    assert 300 <= login_resp.status_code < 400, (
        f"Expected a redirect status code, got {login_resp.status_code}"
    )

    # Assert that the redirect location is the root path '/'
    assert login_resp.headers.get("Location") == "/", (
        f"Expected redirect to '/', got {login_resp.headers.get('Location')}"
    )

    # Assert that a session cookie is set
    assert "Set-Cookie" in login_resp.headers, (
        "Expected a Set-Cookie header to establish a session"
    )

    # Follow the redirect using the same session to verify that the session cookie is sent
    home_resp = session.get(f"{BASE_URL}/", timeout=20)

    # Assert that the home page is accessible after login (any 2xx status code)
    assert 200 <= home_resp.status_code < 300, (
        f"Home page not accessible after login, status {home_resp.status_code}"
    )
