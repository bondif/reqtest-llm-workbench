import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture
def session():
    """
    Returns a requests.Session that can be used for the test.
    If the service requires authentication, perform it here.
    """
    s = requests.Session()
    # NOTE: The requirement mentions "logged-in user" but does not specify
    # how authentication is performed (e.g., /login endpoint, token header, etc.).
    # Implement the appropriate login step here if needed.
    # Example (commented out):
    # login_resp = s.post(f"{BASE_URL}/login", json={"username": "test", "password": "test"}, timeout=TIMEOUT)
    # assert login_resp.status_code == 200
    return s


def test_create_post_inserts_and_redirects(session):
    """
    Verify that POST /create with a title and body creates a new post attributed to the
    logged‑in user and redirects to '/'.
    """
    # Unique test data to avoid collisions with existing posts.
    title = "pytest unique title 9f8b7a6c"
    body = "pytest unique body 3d2e1f0a"

    # Send the creation request. The API contract does not specify the exact
    # success status code, but the requirement states a redirect to '/'.
    resp = session.post(
        f"{BASE_URL}/create",
        json={"title": title, "body": body},
        timeout=TIMEOUT,
        allow_redirects=False,  # capture the redirect response directly
    )

    # Assert that the response is a redirect (any 3xx code is acceptable per requirement).
    assert 300 <= resp.status_code < 400, f"Expected a 3xx redirect, got {resp.status_code}"

    # The Location header should point to '/' (absolute or relative).
    location = resp.headers.get("Location")
    assert location is not None, "Redirect response missing 'Location' header"
    # Accept both '/' and full URLs ending with '/'.
    assert location.rstrip("/") == "" or location.endswith("/"), (
        f"Redirect location should be '/' (got '{location}')"
    )

    # Verify that the new post appears when fetching the home page.
    # The OpenAPI spec does not define the representation of the home page,
    # so we perform a simple textual check.
    home_resp = session.get(f"{BASE_URL}/", timeout=TIMEOUT)
    assert home_resp.status_code == 200, f"Expected 200 from home page, got {home_resp.status_code}"
    # Check that the unique title is present in the response body.
    assert title in home_resp.text, "Created post title not found in home page content"

    # Additional verification of attribution to the logged‑in user is not possible
    # without further API details (e.g., a /me endpoint or post author field).
    # This should be added when such information becomes available.
