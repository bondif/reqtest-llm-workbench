import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:5000"

def test_delete_todo():
    # Generate a unique email to avoid clashes with existing users
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register a new user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=20,
    )
    assert register_resp.status_code == 200, (
        f"User registration failed: {register_resp.status_code} {register_resp.text}"
    )

    # Log in to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=20,
    )
    assert login_resp.status_code == 200, (
        f"Login failed: {login_resp.status_code} {login_resp.text}"
    )
    login_data = login_resp.json()
    assert "accessToken" in login_data, "Login response missing accessToken"
    token_type = login_data.get("tokenType", "Bearer")
    access_token = login_data["accessToken"]
    auth_header = {"Authorization": f"{token_type} {access_token}"}

    # Create a todo item
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Todo to Delete"},
        headers=auth_header,
        timeout=20,
    )
    assert create_resp.status_code == 201, (
        f"Todo creation failed: {create_resp.status_code} {create_resp.text}"
    )
    todo = create_resp.json()
    assert "id" in todo, "Todo creation response missing id"
    todo_id = todo["id"]

    # Delete the created todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_header,
        timeout=20,
    )
    assert delete_resp.status_code == 200, (
        f"Todo deletion failed: {delete_resp.status_code} {delete_resp.text}"
    )

    # Verify the todo no longer exists
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_header,
        timeout=20,
    )
    assert get_resp.status_code == 404, (
        f"Todo still exists after deletion: {get_resp.status_code} {get_resp.text}"
    )
