import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str) -> None:
    """Register a user and assert success."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Registration failed: {response.status_code} {response.text}"
    # No further assertions on response body as spec only documents status code


def login_user(email: str, password: str) -> dict:
    """Login a user and return the token response."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.status_code} {response.text}"
    data = response.json()
    # Assert that the token response contains expected fields
    assert "tokenType" in data, "Missing tokenType in login response"
    assert data["tokenType"] == "Bearer", f"Unexpected tokenType: {data['tokenType']}"
    assert "accessToken" in data and isinstance(data["accessToken"], str) and data["accessToken"], "Missing or empty accessToken"
    assert "expiresIn" in data and isinstance(data["expiresIn"], int), "Missing or invalid expiresIn"
    # refreshToken may be optional; if present, ensure it's a string
    if "refreshToken" in data:
        assert isinstance(data["refreshToken"], str), "refreshToken should be a string"
    return data


def create_todo(token: str, title: str) -> dict:
    """Create a todo item and return the created todo."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    response = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 201, f"Todo creation failed: {response.status_code} {response.text}"
    todo = response.json()
    # Assert that the returned todo has the expected structure
    assert "id" in todo and isinstance(todo["id"], int) and todo["id"] > 0, "Invalid or missing todo id"
    assert "title" in todo and todo["title"] == title, "Todo title mismatch"
    # isComplete defaults to false if not provided
    assert "isComplete" in todo and todo["isComplete"] is False, "isComplete should default to False"
    return todo


def get_todo(token: str, todo_id: int) -> dict:
    """Retrieve a todo by ID."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers, timeout=TIMEOUT)
    assert response.status_code == 200, f"Get todo failed: {response.status_code} {response.text}"
    todo = response.json()
    # Basic validation of returned todo
    assert "id" in todo and todo["id"] == todo_id, "Todo ID mismatch on retrieval"
    assert "title" in todo, "Missing title in retrieved todo"
    assert "isComplete" in todo, "Missing isComplete in retrieved todo"
    return todo


def delete_todo(token: str, todo_id: int) -> requests.Response:
    """Attempt to delete a todo by ID."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.delete(url, headers=headers, timeout=TIMEOUT)
    return response


@pytest.fixture(scope="module")
def unique_user_credentials():
    """Generate unique credentials for two users."""
    uid = uuid.uuid4().hex[:8]
    user_a = {"email": f"userA_{uid}@example.com", "password": "Password123!"}
    user_b = {"email": f"userB_{uid}@example.com", "password": "Password123!"}
    return user_a, user_b


def test_user_a_todo_deletion_by_user_b(unique_user_credentials):
    user_a, user_b = unique_user_credentials

    # Register both users
    register_user(user_a["email"], user_a["password"])
    register_user(user_b["email"], user_b["password"])

    # Login both users
    token_a_resp = login_user(user_a["email"], user_a["password"])
    token_b_resp = login_user(user_b["email"], user_b["password"])
    token_a = token_a_resp["accessToken"]
    token_b = token_b_resp["accessToken"]

    # UserA creates a todo
    todo_title = "Test Todo Item"
    created_todo = create_todo(token_a, todo_title)
    todo_id = created_todo["id"]

    # UserB attempts to delete UserA's todo
    delete_resp = delete_todo(token_b, todo_id)
    assert delete_resp.status_code == 404, f"Expected 404 when UserB deletes UserA's todo, got {delete_resp.status_code}"

    # UserA verifies the todo still exists
    retrieved_todo = get_todo(token_a, todo_id)
    assert retrieved_todo["id"] == todo_id, "Todo ID mismatch after deletion attempt"
    assert retrieved_todo["title"] == todo_title, "Todo title mismatch after deletion attempt"
    # isComplete should remain False as it was not changed
    assert retrieved_todo["isComplete"] is False, "isComplete should remain False after deletion attempt"
    # No further assertions on other fields as they are not specified in the requirement
    # Note: If the API returns additional fields, they are ignored here to avoid brittle tests
    # The test focuses only on the behavior explicitly required by the specification
    # and the natural-language requirement.
