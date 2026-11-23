import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def _signup(email: str, password: str, full_name: str = None):
    payload = {"email": email, "password": password}
    if full_name:
        payload["full_name"] = full_name
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload, timeout=20)
    resp.raise_for_status()
    return resp.json()  # UserPublic

def _login(email: str, password: str):
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token",
                         data=data,
                         timeout=20)
    resp.raise_for_status()
    return resp.json()["access_token"]

def _create_item(token: str, title: str, description: str = None):
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/",
                         json=payload,
                         headers=headers,
                         timeout=20)
    resp.raise_for_status()
    return resp.json()  # ItemPublic

@pytest.mark.parametrize("user_role", ["user_a", "user_b"])
def test_user_cannot_read_other_user_item(user_role):
    # Unique credentials
    pwd = "Password123!"
    email_a = f"user_a_{uuid.uuid4().hex[:8]}@example.com"
    email_b = f"user_b_{uuid.uuid4().hex[:8]}@example.com"

    # 1. Register both users
    _signup(email_a, pwd)
    _signup(email_b, pwd)

    # 2. Login both users
    token_a = _login(email_a, pwd)
    token_b = _login(email_b, pwd)

    # 3. User A creates an item
    item = _create_item(token_a, title="Secret Item", description="Top secret")
    item_id = item["id"]

    # 4. User B attempts to read User A's item
    headers_b = {"Authorization": f"Bearer {token_b}"}
    resp = requests.get(f"{BASE_URL}/api/v1/items/{item_id}",
                        headers=headers_b,
                        timeout=20)

    # 5. Assert access is denied (403 Forbidden or 404 Not Found)
    assert resp.status_code in (403, 404), (
        f"Expected 403 or 404, got {resp.status_code}: {resp.text}"
    )
