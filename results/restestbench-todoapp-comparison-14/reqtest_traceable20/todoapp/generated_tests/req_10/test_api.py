import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds

def test_put_todo_id_mismatch_returns_400():
    # Generate unique user credentials to avoid clashes with existing data
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # 1. Register a new user
    register_payload = {"email": unique_email, "password": password}
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        timeout=TIMEOUT,
    )
    # The spec defines 200 as success for registration
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.status_code} {register_resp.text}"

    # 2. Login to obtain a JWT token
    login_payload = {"email": unique_email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=TIMEOUT,
    )
    # The spec defines 200 as success for login
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_data = login_resp.json()
    # The token is expected under 'accessToken'
    assert "accessToken" in login_data, "Login response missing accessToken"
    token = login_data["accessToken"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # 3. Create a new todo item
    todo_payload = {"title": "Test todo item"}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_header,
        timeout=TIMEOUT,
    )
    # The spec defines 201 as success for creation
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.status_code} {create_resp.text}"
    todo_data = create_resp.json()
    # The created todo should contain an 'id' field
    assert "id" in todo_data, "Created todo missing 'id'"
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int), f"Todo id is not an integer: {todo_id}"

    # 4. Attempt to update the todo with a mismatched id in the body
    # Use a different id (e.g., todo_id + 1) to trigger the ID mismatch
    mismatched_id = todo_id + 1
    update_payload = {"id": mismatched_id, "title": "Updated title"}
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=auth_header,
        timeout=TIMEOUT,
    )
    # The spec defines 400 as the response for an ID mismatch
    assert update_resp.status_code == 400, (
        f"Expected 400 Bad Request for ID mismatch, got {update_resp.status_code} {update_resp.text}"
    )
    # Optional: verify that the response contains validation error details
    # (not required by the spec, but useful for debugging)
    # update_error = update_resp.json()
    # assert "errors" in update_error, "Error response missing 'errors' field"

# Note: The test will fail if any of the expected status codes are not returned,
# indicating a defect in the service implementation.
