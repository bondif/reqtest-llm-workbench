import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def test_register_login_create_and_get_todo():
    # Generate a unique email for registration
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"

    # 1. Register a new user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.status_code}"

    # 2. Login with the newly created credentials
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code}"
    login_data = login_resp.json()
    token_type = login_data.get("tokenType")
    access_token = login_data.get("accessToken")
    assert token_type, "Missing tokenType in login response"
    assert access_token, "Missing accessToken in login response"
    # Use the returned token type (e.g., "Bearer") as specified by the spec
    auth_header = {"Authorization": f"{token_type} {access_token}"}

    # 3. Create a new todo with title 'My Test Todo'
    todo_title = "My Test Todo"
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": todo_title},
        headers=auth_header,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.status_code}"
    todo_data = create_resp.json()
    todo_id = todo_data.get("id")
    assert todo_id is not None, "Missing todo ID in creation response"
    assert todo_data.get("title") == todo_title, "Todo title mismatch after creation"
    # The spec defines isComplete as boolean; default should be False
    assert todo_data.get("isComplete") is False, "Todo isComplete should be False after creation"

    # 4. Retrieve the created todo by ID
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_header,
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Todo retrieval failed: {get_resp.status_code}"
    retrieved_todo = get_resp.json()
    assert retrieved_todo.get("id") == todo_id, "Retrieved todo ID does not match"
    assert retrieved_todo.get("title") == todo_title, "Retrieved todo title mismatch"
    assert retrieved_todo.get("isComplete") is False, "Retrieved todo isComplete should be False"
