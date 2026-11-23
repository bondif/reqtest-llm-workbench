import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"

def test_register_and_login():
    # Register a new user with the specified credentials
    register_payload = {"email": "testuser@example.com", "password": "SecureP@ss123"}
    reg_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload, timeout=20)
    assert reg_resp.status_code == 200, f"Expected 200 OK on register, got {reg_resp.status_code}"

    # Login with the same credentials and verify a token is returned
    login_payload = {"email": "testuser@example.com", "password": "SecureP@ss123"}
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload, timeout=20)
    assert login_resp.status_code == 200, f"Expected 200 OK on login, got {login_resp.status_code}"

    login_data = login_resp.json()
    # Assert that all required fields are present in the response
    for field in ("tokenType", "accessToken", "expiresIn", "refreshToken"):
        assert field in login_data, f"Missing field {field} in login response"

    # Basic type and content checks
    assert isinstance(login_data["tokenType"], str), "tokenType should be a string"
    assert isinstance(login_data["accessToken"], str) and login_data["accessToken"], "accessToken should be a non-empty string"
    assert isinstance(login_data["expiresIn"], int), "expiresIn should be an integer"
    assert isinstance(login_data["refreshToken"], str), "refreshToken should be a string"
    # Optional: ensure expiresIn is positive
    assert login_data["expiresIn"] > 0, "expiresIn should be a positive integer"
