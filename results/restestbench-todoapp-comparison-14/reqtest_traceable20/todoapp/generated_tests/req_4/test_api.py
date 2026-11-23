import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"

def test_get_nonexistent_todo_returns_404():
    # Register a new user with a unique email address
    user_email = f"test_{uuid.uuid4().hex}@example.com"
    user_password = "Password123!"
    register_payload = {"email": user_email, "password": user_password}
    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        timeout=20,
    )
    assert reg_resp.status_code == 200, (
        f"Registration failed: {reg_resp.status_code} {reg_resp.text}"
    )

    # Log in to obtain an access token
    login_payload = {"email": user_email, "password": user_password}
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=20,
    )
    assert login_resp.status_code == 200, (
        f"Login failed: {login_resp.status_code} {login_resp.text}"
    )
    login_data = login_resp.json()
    assert "accessToken" in login_data, "Login response missing accessToken"
    token = login_data["accessToken"]

    # Attempt to retrieve a non-existent todo item
    headers = {"Authorization": f"Bearer {token}"}
    todo_resp = requests.get(
        f"{BASE_URL}/todos/99999",
        headers=headers,
        timeout=20,
    )
    assert todo_resp.status_code == 404, (
        f"Expected 404 for nonexistent todo, got {todo_resp.status_code}"
    )
