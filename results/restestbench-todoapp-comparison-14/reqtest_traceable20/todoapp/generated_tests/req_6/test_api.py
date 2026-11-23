import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def test_todo_delete_flow():
    # Generate a unique email to avoid conflicts
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # 1. Register a new user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, (
        f"User registration failed: {register_resp.status_code} {register_resp.text}"
    )

    # 2. Login to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, (
        f"User login failed: {login_resp.status_code} {login_resp.text}"
    )
    login_data = login_resp.json()
    assert (
        login_data.get("tokenType") == "Bearer"
    ), "Login response missing or incorrect tokenType"
    assert (
        isinstance(login_data.get("accessToken"), str) and login_data["accessToken"]
    ), "Login response missing accessToken"
    token = login_data["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Create a todo item
    todo_payload = {"title": "Todo to Delete"}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, (
        f"Todo creation failed: {create_resp.status_code} {create_resp.text}"
    )
    todo = create_resp.json()
    assert isinstance(todo.get("id"), int), "Todo ID missing or not an integer"
    assert todo.get("title") == "Todo to Delete", "Todo title mismatch"
    todo_id = todo["id"]

    # 4. Delete the created todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert delete_resp.status_code == 200, (
        f"Todo deletion failed: {delete_resp.status_code} {delete_resp.text}"
    )

    # 5. Verify the todo no longer exists
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 404, (
        f"Expected 404 after deletion, got {get_resp.status_code}"
    )
