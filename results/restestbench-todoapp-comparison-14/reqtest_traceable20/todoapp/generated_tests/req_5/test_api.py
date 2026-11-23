import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds, to avoid hanging on stalled endpoints


def register_user(email: str, password: str) -> requests.Response:
    """
    Register a new user. Expects HTTP 200 on success.
    """
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Register failed for {email}: {resp.status_code} {resp.text}"
    return resp


def login_user(email: str, password: str) -> str:
    """
    Login a user and return the Authorization header value.
    Expects HTTP 200 on success and a JSON body containing tokenType and accessToken.
    """
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Login failed for {email}: {resp.status_code} {resp.text}"
    data = resp.json()
    token_type = data.get("tokenType", "Bearer")
    access_token = data["accessToken"]
    return f"{token_type} {access_token}"


def create_todo(token: str, title: str = "Test Todo") -> int:
    """
    Create a todo item for the authenticated user.
    Expects HTTP 201 on success and returns the created todo's ID.
    """
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": token}
    payload = {"title": title}
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Todo creation failed: {resp.status_code} {resp.text}"
    todo = resp.json()
    todo_id = todo.get("id")
    assert todo_id is not None, "Todo ID not returned in creation response"
    return todo_id


def get_todo(token: str, todo_id: int) -> requests.Response:
    """
    Retrieve a specific todo by ID for the authenticated user.
    Returns the full Response object for status code inspection.
    """
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": token}
    resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    return resp


@pytest.mark.parametrize("user_role", ["userA", "userB"])
def test_user_access_control(user_role):
    """
    Test that a user cannot access another user's todo.
    The test registers two users, logs them in, creates a todo with userA,
    and verifies that userB receives a 404 Not Found when attempting to access it.
    """
    # Generate unique test data to avoid collisions
    email_a = f"userA_{uuid.uuid4().hex}@example.com"
    email_b = f"userB_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register and login userA
    register_user(email_a, password)
    token_a = login_user(email_a, password)

    # Register and login userB
    register_user(email_b, password)
    token_b = login_user(email_b, password)

    # UserA creates a todo and records its ID
    todo_id = create_todo(token_a)

    # UserB attempts to retrieve the todo created by userA
    resp = get_todo(token_b, todo_id)

    # Requirement: status 404 Not Found because userB does not own the todo
    assert resp.status_code == 404, (
        f"Expected 404 for unauthorized access by userB, got {resp.status_code}"
    )
    # The test will fail if the service incorrectly returns 200, 401, 403, or any other status
    # This assertion directly reflects the requirement and does not rely on undocumented behavior.
