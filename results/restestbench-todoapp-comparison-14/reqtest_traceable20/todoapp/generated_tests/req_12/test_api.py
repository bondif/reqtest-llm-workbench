import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str) -> None:
    """Register a user and assert success."""
    payload = {"email": email, "password": password}
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Register failed: {resp.status_code} {resp.text}"


def login_user(email: str, password: str) -> str:
    """Login a user and return the access token."""
    payload = {"email": email, "password": password}
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "accessToken" in data, "Login response missing accessToken"
    return data["accessToken"]


def create_todo(token: str, title: str) -> int:
    """Create a todo and return its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    resp = requests.post(
        f"{BASE_URL}/todos",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Create todo failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert isinstance(data.get("id"), int), "Todo ID is not an integer"
    assert data.get("title") == title, "Todo title mismatch after creation"
    return data["id"]


def get_todo(token: str, todo_id: int) -> dict:
    """Retrieve a todo by ID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Get todo failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert isinstance(data.get("id"), int), "Todo ID is not an integer in GET response"
    assert isinstance(data.get("title"), str), "Todo title is not a string in GET response"
    assert isinstance(data.get("isComplete"), bool), "Todo isComplete is not a boolean in GET response"
    return data


def update_todo(token: str, todo_id: int, title: str) -> requests.Response:
    """Attempt to update a todo and return the response."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    return resp


@pytest.mark.timeout(120)
def test_user_a_cannot_be_hacked_by_user_b():
    # Unique credentials for two users
    user_a_email = f"{uuid.uuid4()}@example.com"
    user_b_email = f"{uuid.uuid4()}@example.com"
    password = "Password123!"

    # Register both users
    register_user(user_a_email, password)
    register_user(user_b_email, password)

    # Login both users
    token_a = login_user(user_a_email, password)
    token_b = login_user(user_b_email, password)

    # UserA creates a todo
    todo_title = "UserA Todo"
    todo_id = create_todo(token_a, todo_title)

    # UserB attempts to update UserA's todo
    hacked_title = "Hacked"
    resp_put = update_todo(token_b, todo_id, hacked_title)
    assert resp_put.status_code == 404, f"Expected 404 when UserB updates UserA's todo, got {resp_put.status_code}"

    # UserA verifies the todo remains unchanged
    todo_data = get_todo(token_a, todo_id)
    assert todo_data["title"] == todo_title, "Todo title was altered by unauthorized update"
    assert todo_data["id"] == todo_id, "Todo ID changed unexpectedly"
    # The following assertion ensures the todo still exists and is owned by UserA
    assert todo_data["isComplete"] is False, "Todo completion status changed unexpectedly"

    # Ensure the response contains the expected fields
    assert "id" in todo_data, "GET response missing 'id'"
    assert "title" in todo_data, "GET response missing 'title'"
    assert "isComplete" in todo_data, "GET response missing 'isComplete'"
