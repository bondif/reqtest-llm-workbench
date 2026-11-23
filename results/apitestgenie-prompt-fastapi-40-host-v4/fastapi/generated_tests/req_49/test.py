import requests

BASE_URL = "http://127.0.0.1:8000"

def test_signup_full_name_too_long():
    """
    Verify that attempting to register a user with a full_name longer than 255 characters
    results in a 422 Unprocessable Entity response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256  # 256 characters
    }
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"
