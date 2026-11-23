import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"

def test_get_todos_without_auth_returns_401():
    """
    Requirement: Call GET /todos without providing any Authorization header or token.
    Verify the response status is 401 Unauthorized.
    """
    url = f"{BASE_URL}/todos"
    response = requests.get(url, timeout=20)
    assert response.status_code == 401, f"Expected 401 Unauthorized, got {response.status_code}"
