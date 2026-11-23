import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds per request to avoid hanging


def test_user_specific_todos():
    """
    Test that each user can only see their own todos.
    """
    # Generate unique emails for the two test users
    email_a = f"userA_{uuid.uuid4().hex}@example.com"
    email_b = f"userB_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    # Register user A
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email_a, "password": password},
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User A registration failed: {resp.text}"

    # Register user B
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email_b, "password": password},
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User B registration failed: {resp.text}"

    # Login user A
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email_a, "password": password},
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User A login failed: {resp.text}"
    token_a = resp.json()["accessToken"]

    # Login user B
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email_b, "password": password},
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User B login failed: {resp.text}"
    token_b = resp.json()["accessToken"]

    # Helper headers for authenticated requests
    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # User A creates a todo
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "UserA Todo"},
        headers=headers_a,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"User A todo creation failed: {resp.text}"
    todo_a = resp.json()

    # User B creates a todo
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "UserB Todo"},
        headers=headers_b,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"User B todo creation failed: {resp.text}"
    todo_b = resp.json()

    # User A retrieves their todos
    resp = requests.get(
        f"{BASE_URL}/todos",
        headers=headers_a,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"User A get todos failed: {resp.text}"
    todos = resp.json()
    assert isinstance(todos, list), "Todos response is not a list"

    # Verify that exactly one todo is returned and it belongs to User A
    assert len(todos) == 1, f"Expected 1 todo for User A, got {len(todos)}"
    assert todos[0]["title"] == "UserA Todo", (
        f"Expected title 'UserA Todo', got {todos[0].get('title')}"
    )

    # Verify that User B's todo is not visible to User A
    titles = [t.get("title") for t in todos]
    assert "UserB Todo" not in titles, "User B's todo should not be visible to User A"
