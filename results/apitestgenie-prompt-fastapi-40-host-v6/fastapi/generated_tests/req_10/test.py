import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def get_token(username: str, password: str) -> str:
    """
    Helper to obtain an OAuth2 access token using the provided credentials.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {"username": username, "password": password}
    resp = requests.post(url, data=data, timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def test_delete_nonexistent_item_as_superuser():
    """
    Attempt to delete a non‑existent item as a superuser and verify the
    expected 404 response and error detail.
    """
    # 1. Authenticate as superuser
    token = get_token("admin@example.com", "password123")
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Generate a UUID that is very unlikely to exist in the database
    non_existent_id = str(uuid.uuid4())

    # 3. Attempt to delete the non‑existent item
    url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    resp = requests.delete(url, headers=headers, timeout=20)

    # 4. Assert the response status code and body
    assert resp.status_code == 404, f"Expected 404, got {resp.status_code}"
    json_resp = resp.json()
    assert "detail" in json_resp, "Response JSON missing 'detail' field"
    assert json_resp["detail"] == "Item not found", (
        f"Unexpected detail message: {json_resp['detail']}"
    )
