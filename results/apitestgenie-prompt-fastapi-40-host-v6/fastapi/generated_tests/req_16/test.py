import requests

BASE_URL = "http://127.0.0.1:8000"

def test_password_recovery_nonexistent_user():
    """
    Verify that attempting to recover a password for a non‑existent user
    returns a 404 status code.
    """
    email = "jVgQr@example.com"
    url = f"{BASE_URL}/api/v1/password-recovery/{email}"
    response = requests.post(url, timeout=20)

    # The API should respond with 404 for a user that does not exist.
    assert response.status_code == 404, (
        f"Expected 404 for non‑existent user, got {response.status_code}: "
        f"{response.text}"
    )
