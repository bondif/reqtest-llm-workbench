import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds

def register_user(email: str, password: str) -> None:
    """Register a new user. Expects a 200 OK response."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Registration failed for {email}: {resp.status_code} {resp.text}"

def login_user(email: str, password: str) -> str:
    """Login and return the access token. Expects a 200 OK response."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Login failed for {email}: {resp.status_code} {resp.text}"
    data = resp.json()
    # The spec defines tokenType and accessToken; we use accessToken.
    assert "accessToken" in data, f"Login response missing accessToken: {data}"
    return data["accessToken"]

def create_todo(token: str, title: str) -> int:
    """Create a todo and return its ID. Expects a 201 Created response."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Todo creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "id" in data, f"Todo creation response missing id: {data}"
    return data["id"]

def update_todo(token: str, todo_id: int, title: str) -> requests.Response:
    """Attempt to update a todo. Returns the raw response."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    resp = requests.put(url, json=payload, headers=headers, timeout=TIMEOUT)
    return resp

def get_todo(token: str, todo_id: int) -> dict:
    """Retrieve a todo. Expects a 200 OK response."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get todo failed: {resp.status_code} {resp.text}"
    return resp.json()

@pytest.mark.timeout(TIMEOUT)
def test_user_a_cannot_be_updated_by_user_b():
    # Unique credentials for two users
    user_a_email = f"userA_{uuid.uuid4().hex}@example.com"
    user_b_email = f"userB_{uuid.uuid4().hex}@example.com"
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
    resp = update_todo(token_b, todo_id, hacked_title)
    # The requirement specifies that the response status should be 404 Not Found
    assert resp.status_code == 404, f"Expected 404 when UserB updates UserA's todo, got {resp.status_code}"

    # UserA retrieves the todo to verify the title remains unchanged
    todo = get_todo(token_a, todo_id)
    # The spec guarantees that the response contains a 'title' field
    assert todo.get("title") == todo_title, f"Todo title was altered: expected '{todo_title}', got '{todo.get('title')}'"

    # Optional: Verify that the todo still exists and is not deleted
    # (not required by the spec, but ensures the todo was not removed)
    assert "id" in todo, f"Todo response missing id: {todo}"
    assert todo["id"] == todo_id, f"Todo ID mismatch: expected {todo_id}, got {todo['id']}"
