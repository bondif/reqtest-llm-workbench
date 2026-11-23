import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def register_user(email: str, password: str) -> requests.Response:
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, timeout=TIMEOUT)


def login_user(email: str, password: str) -> requests.Response:
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload, timeout=TIMEOUT)


def create_todo(token: str, title: str) -> requests.Response:
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    return requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)


def get_todo(token: str, todo_id: int) -> requests.Response:
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=TIMEOUT)


@pytest.mark.parametrize("title", ["My Test Todo"])
def test_register_login_create_and_get_todo(title):
    # Generate unique user credentials
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "Password123!"

    # 1. Register a new user
    reg_resp = register_user(email, password)
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.status_code} {reg_resp.text}"

    # 2. Login with the same credentials
    login_resp = login_user(email, password)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_data = login_resp.json()
    assert "accessToken" in login_data, "Login response missing accessToken"
    token = login_data["accessToken"]

    # 3. Create a new todo
    create_resp = create_todo(token, title)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.status_code} {create_resp.text}"
    todo_data = create_resp.json()
    assert isinstance(todo_data, dict), "Todo creation response is not a JSON object"
    assert "id" in todo_data, "Todo creation response missing id"
    assert "title" in todo_data, "Todo creation response missing title"
    assert "isComplete" in todo_data, "Todo creation response missing isComplete"
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int), "Todo id is not an integer"
    assert todo_data["title"] == title, f"Todo title mismatch: expected {title}, got {todo_data['title']}"
    assert todo_data["isComplete"] is False, f"Todo isComplete should be False, got {todo_data['isComplete']}"

    # 4. Retrieve the todo by ID
    get_resp = get_todo(token, todo_id)
    assert get_resp.status_code == 200, f"Get todo failed: {get_resp.status_code} {get_resp.text}"
    get_data = get_resp.json()
    assert isinstance(get_data, dict), "Get todo response is not a JSON object"
    assert get_data.get("id") == todo_id, f"Todo ID mismatch: expected {todo_id}, got {get_data.get('id')}"
    assert get_data.get("title") == title, f"Todo title mismatch: expected {title}, got {get_data.get('title')}"
    # The isComplete field is documented; we assert its value
    assert get_data.get("isComplete") is False, f"Todo isComplete should be False, got {get_data.get('isComplete')}"
    # Ensure the returned object contains the expected keys
    assert set(get_data.keys()) >= {"id", "title", "isComplete"}, "Get todo response missing expected keys"

    # Note: No additional assertions are made beyond the documented behavior.
