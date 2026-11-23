import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str) -> None:
    """Register a new user. Expects HTTP 200."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Registration failed for {email}: {resp.status_code} {resp.text}"


def login_user(email: str, password: str) -> str:
    """Login and return the bearer token. Expects HTTP 200."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Login failed for {email}: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "tokenType" in data and "accessToken" in data, "Missing token fields in login response"
    return f"{data['tokenType']} {data['accessToken']}"


def create_todo(token: str, title: str) -> int:
    """Create a todo and return its ID. Expects HTTP 201."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": token}
    payload = {"title": title}
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Todo creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "id" in data, "Todo creation response missing 'id'"
    assert isinstance(data["id"], int), "'id' is not an integer"
    return data["id"]


def delete_todo(token: str, todo_id: int) -> requests.Response:
    """Attempt to delete a todo. Returns the response."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": token}
    return requests.delete(url, headers=headers, timeout=TIMEOUT)


def get_todo(token: str, todo_id: int) -> dict:
    """Retrieve a todo. Expects HTTP 200."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": token}
    resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get todo failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "id" in data and "title" in data and "isComplete" in data, "Missing fields in todo response"
    assert isinstance(data["id"], int), "'id' is not an integer"
    assert isinstance(data["isComplete"], bool), "'isComplete' is not a boolean"
    return data


@pytest.mark.timeout(TIMEOUT)
def test_user_b_cannot_delete_other_user_todo():
    # Unique test data
    user_a_email = f"userA_{uuid.uuid4().hex}@example.com"
    user_b_email = f"userB_{uuid.uuid4().hex}@example.com"
    password = "Password123!"
    todo_title = f"Todo {uuid.uuid4().hex}"

    # Register users
    register_user(user_a_email, password)
    register_user(user_b_email, password)

    # Login users
    token_a = login_user(user_a_email, password)
    token_b = login_user(user_b_email, password)

    # User A creates a todo
    todo_id = create_todo(token_a, todo_title)

    # User B attempts to delete User A's todo
    delete_resp = delete_todo(token_b, todo_id)
    assert delete_resp.status_code == 404, (
        f"Expected 404 when User B deletes User A's todo, got {delete_resp.status_code}"
    )

    # User A verifies the todo still exists
    todo_data = get_todo(token_a, todo_id)
    assert todo_data["id"] == todo_id, "Todo ID mismatch after failed delete"
    assert todo_data["title"] == todo_title, "Todo title mismatch after failed delete"
    # The isComplete field is unspecified; just ensure it's a boolean
    assert isinstance(todo_data["isComplete"], bool), "isComplete is not a boolean"
