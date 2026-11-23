import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def test_update_todo_is_complete_and_title():
    # Generate unique user credentials
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # 1. Register a new user
    register_payload = {"email": unique_email, "password": password}
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # 2. Login to obtain access token
    login_payload = {"email": unique_email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert "accessToken" in login_data, "Login response missing accessToken"
    token = login_data["accessToken"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # 3. Create a new todo with title 'Original Todo'
    create_payload = {"title": "Original Todo"}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=create_payload,
        headers={"Content-Type": "application/json", **auth_header},
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo = create_resp.json()
    assert todo.get("title") == "Original Todo", "Created todo title mismatch"
    assert todo.get("isComplete") is False, "New todo should be incomplete by default"
    todo_id = todo.get("id")
    assert isinstance(todo_id, int), "Todo ID should be an integer"

    # 4. Update the todo: set isComplete=true and title='Updated Todo'
    update_payload = {"id": todo_id, "title": "Updated Todo", "isComplete": True}
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers={"Content-Type": "application/json", **auth_header},
        timeout=TIMEOUT,
    )
    assert update_resp.status_code == 200, f"Todo update failed: {update_resp.text}"

    # 5. Retrieve the todo and verify updated fields
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Content-Type": "application/json", **auth_header},
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Todo retrieval failed: {get_resp.text}"
    updated_todo = get_resp.json()
    assert updated_todo.get("id") == todo_id, "Todo ID changed after update"
    assert updated_todo.get("title") == "Updated Todo", "Todo title not updated"
    assert updated_todo.get("isComplete") is True, "Todo completion status not updated"

    # All assertions passed: the service behaves as required
    # Note: The test uses only documented behavior from the OpenAPI spec and
    # does not assert any undocumented side effects.
