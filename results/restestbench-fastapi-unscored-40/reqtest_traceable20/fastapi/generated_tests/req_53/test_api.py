import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
SIGNUP_URL = f"{BASE_URL}/api/v1/users/signup"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ITEMS_URL = f"{BASE_URL}/api/v1/items/"

@pytest.mark.timeout(30)
def test_create_item_with_empty_title():
    # Register a new user
    signup_payload = {"email": "test53@example.com", "password": "validpass123"}
    r = requests.post(SIGNUP_URL, json=signup_payload, timeout=20)
    assert r.status_code == 200, f"Signup failed: {r.status_code} {r.text}"
    # Login to obtain an access token
    login_payload = {"username": "test53@example.com", "password": "validpass123"}
    r = requests.post(LOGIN_URL, data=login_payload, timeout=20)
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    token = r.json().get("access_token")
    assert token, "No access token returned after login"
    headers = {"Authorization": f"Bearer {token}"}
    # Attempt to create an item with an empty title
    item_payload = {"title": "", "description": "Test description"}
    r = requests.post(ITEMS_URL, json=item_payload, headers=headers, timeout=20)
    # The service should reject the request with a 422 Unprocessable Entity
    assert r.status_code == 422, f"Expected 422, got {r.status_code}"
    # The response body should contain validation details
    assert "detail" in r.json(), "Response missing validation error details"
    # Optional: ensure the detail is a list (as per OpenAPI spec)
    assert isinstance(r.json()["detail"], list), "Validation details should be a list"
