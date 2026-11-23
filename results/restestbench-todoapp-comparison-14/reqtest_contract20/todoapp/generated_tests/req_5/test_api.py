import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def _register_user(email: str, password: str) -> requests.Response:
    """Register a new user."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, timeout=TIMEOUT)


def _login_user(email: str, password: str) -> requests.Response:
    """Login a user and return the response."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, timeout=TIMEOUT)


def _create_todo(token: str, title: str) -> requests.Response:
    """Create a new todo for the authenticated user."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    return requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)


def _get_todo(token: str, todo_id: int) -> requests.Response:
    """Retrieve a todo by ID for the authenticated user."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=TIMEOUT)


@pytest.mark.timeout(TIMEOUT)
def test_user_access_control_on_todo():
    # Generate unique test data
    user_a_email = f"{uuid.uuid4()}@example.com"
    user_b_email = f"{uuid.uuid4()}@example.com"
    password = "TestPassword123!"
    todo_title = f"Todo {uuid.uuid4()}"

    # Register User A
    resp = _register_user(user_a_email, password)
    assert resp.status_code == 200, f"User A registration failed: {resp.text}"

    # Register User B
    resp = _register_user(user_b_email, password)
    assert resp.status_code == 200, f"User B registration failed: {resp.text}"

    # Login User A
    resp = _login_user(user_a_email, password)
    assert resp.status_code == 200, f"User A login failed: {resp.text}"
    data = resp.json()
    assert "accessToken" in data, "User A login response missing accessToken"
    token_a = data["accessToken"]
    assert isinstance(token_a, str) and token_a, "User A accessToken is invalid"

    # Login User B
    resp = _login_user(user_b_email, password)
    assert resp.status_code == 200, f"User B login failed: {resp.text}"
    data = resp.json()
    assert "accessToken" in data, "User B login response missing accessToken"
    token_b = data["accessToken"]
    assert isinstance(token_b, str) and token_b, "User B accessToken is invalid"

    # User A creates a todo
    resp = _create_todo(token_a, todo_title)
    assert resp.status_code == 201, f"Todo creation failed: {resp.text}"
    todo_data = resp.json()
    assert "id" in todo_data, "Todo creation response missing id"
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int), "Todo id is not an integer"

    # User B attempts to retrieve User A's todo
    resp = _get_todo(token_b, todo_id)
    # The OpenAPI spec does not specify the body for a 404 response, so we only check the status code
    assert resp.status_code == 404, f"Expected 404 when User B accesses User A's todo, got {resp.status_code}"
    # Optional: ensure the response body is empty or contains a message (not required by spec)
    # assert not resp.content, "Expected empty body for 404 response"
    # or
    # assert "not found" in resp.text.lower(), "Expected 'not found' message in 404 response"
    # The above assertions are commented out because the spec does not mandate a specific body.
