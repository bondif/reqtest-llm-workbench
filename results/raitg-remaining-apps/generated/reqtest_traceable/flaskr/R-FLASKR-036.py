import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def test_user():
    """
    Create a test user for login tests. If the user already exists, ignore the error.
    """
    username = "CaseTestUser"
    password = "Password123"
    register_url = f"{BASE_URL}/auth/register"
    # Attempt to register the user; ignore if already exists
    try:
        resp = requests.post(
            register_url,
            json={"username": username, "password": password},
            timeout=20,
        )
        # If registration succeeded or user already exists, proceed
        if resp.status_code not in (200, 201, 409):
            # Unexpected status code; raise to fail the test
            resp.raise_for_status()
    except requests.RequestException as e:
        pytest.fail(f"Failed to register test user: {e}")
    return {"username": username, "password": password}

def test_username_case_sensitivity(test_user):
    """
    The system shall treat usernames as case-sensitive on POST /auth/login.
    """
    login_url = f"{BASE_URL}/auth/login"

    # Successful login with correct case
    resp_success = requests.post(
        login_url,
        json={"username": test_user["username"], "password": test_user["password"]},
        timeout=20,
    )
    assert 200 <= resp_success.status_code < 300, (
        f"Expected success status code for correct case, got {resp_success.status_code}"
    )

    # Failed login with different case
    wrong_case_username = test_user["username"].lower()
    resp_fail = requests.post(
        login_url,
        json={"username": wrong_case_username, "password": test_user["password"]},
        timeout=20,
    )
    assert resp_fail.status_code == 401, (
        f"Expected 401 Unauthorized for wrong case username, got {resp_fail.status_code}"
    )

    # Optional: ensure that wrong password also fails (not required by the spec)
    # This assertion is added for completeness but not strictly required by the requirement.
    resp_wrong_pass = requests.post(
        login_url,
        json={"username": test_user["username"], "password": "WrongPassword"},
        timeout=20,
    )
    assert resp_wrong_pass.status_code == 401, (
        f"Expected 401 Unauthorized for wrong password, got {resp_wrong_pass.status_code}"
    )
