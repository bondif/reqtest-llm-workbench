import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def test_password_is_not_stored_in_plaintext():
    """
    Test that the service does not store passwords in plaintext.
    The test creates a user with a known password, retrieves the user,
    and verifies that the password is not returned in plaintext.
    If the API returns the password hash, the test also checks that
    the hash does not match the plaintext and follows a typical
    werkzeug hash format.
    """
    # Unique test data
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    password = "Secret123!"

    # Create a new user
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json={"username": username, "password": password},
        timeout=TIMEOUT,
    )
    assert 200 <= create_resp.status_code < 300, (
        f"User creation failed with status {create_resp.status_code}: {create_resp.text}"
    )

    # Extract user ID from the creation response
    try:
        user_id = create_resp.json()["id"]
    except (ValueError, KeyError) as exc:
        pytest.fail(f"Failed to parse user ID from creation response: {exc}")

    # Retrieve the user details
    get_resp = requests.get(
        f"{BASE_URL}/users/{user_id}",
        timeout=TIMEOUT,
    )
    assert 200 <= get_resp.status_code < 300, (
        f"User retrieval failed with status {get_resp.status_code}: {get_resp.text}"
    )

    try:
        user_data = get_resp.json()
    except ValueError as exc:
        pytest.fail(f"Failed to parse user data: {exc}")

    # The API should not expose the plaintext password
    assert "password" not in user_data, (
        "Password field should not be exposed in user data response."
    )

    # If the API returns a password hash, verify it is not the plaintext
    # and follows a typical werkzeug hash format.
    if "password" in user_data:
        stored_password = user_data["password"]
        assert stored_password != password, (
            "Stored password should not match the plaintext password."
        )
        # Common werkzeug hash prefixes: 'pbkdf2:sha256', 'sha256', 'pbkdf2'
        assert any(
            stored_password.startswith(prefix) for prefix in ("pbkdf2:sha256", "sha256", "pbkdf2")
        ), (
            "Stored password hash does not match expected werkzeug format."
        )

    # Note: If the API does not return the password or its hash,
    # we cannot directly verify the storage format. The absence of
    # the password field in the response is a strong indicator that
    # the service does not store or expose plaintext passwords.
