import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds

def test_put_nonexistent_todo_returns_404():
    """
    Register a new user, log in to obtain a JWT, then attempt to update a
    non‑existent todo (id=99999). The service should respond with 404 Not
    Found.
    """
    # Unique test data
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "Password123!"

    # 1. Register the user
    register_url = f"{BASE_URL}/users/register"
    register_payload = {"email": email, "password": password}
    register_headers = {"Content-Type": "application/json"}
    reg_resp = requests.post(
        register_url,
        json=register_payload,
        headers=register_headers,
        timeout=TIMEOUT,
    )
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"

    # 2. Log in to obtain JWT
    login_url = f"{BASE_URL}/users/login"
    login_payload = {"email": email, "password": password}
    login_headers = {"Content-Type": "application/json"}
    login_resp = requests.post(
        login_url,
        json=login_payload,
        headers=login_headers,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "accessToken" in login_data, "Login response missing accessToken"
    token = login_data["accessToken"]

    # 3. Attempt to update a non‑existent todo
    todo_id = 99999
    put_url = f"{BASE_URL}/todos/{todo_id}"
    put_payload = {"id": todo_id, "title": "Test", "isComplete": False}
    put_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }
    put_resp = requests.put(
        put_url,
        json=put_payload,
        headers=put_headers,
        timeout=TIMEOUT,
    )
    # The requirement explicitly expects a 404 Not Found response
    assert put_resp.status_code == 404, f"Expected 404, got {put_resp.status_code}"
    # No further assertions about the response body are required by the spec.
