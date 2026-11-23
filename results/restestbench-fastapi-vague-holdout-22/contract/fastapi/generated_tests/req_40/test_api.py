import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds per request


def test_superuser_cannot_delete_own_account():
    """
    Verify that a superuser cannot delete their own account.
    The test creates a new user, promotes it to superuser, logs in,
    attempts to delete the account via the protected endpoint, and
    asserts that the deletion is not successful while the user still exists.
    """
    # Unique test data
    unique_email = f"test_superuser_{uuid.uuid4().hex}@example.com"
    password = "Password123!"
    full_name = "Test Superuser"

    # 1. Create a new user (non-superuser)
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json={
            "email": unique_email,
            "password": password,
            "full_name": full_name,
        },
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 200, f"User creation failed: {create_resp.text}"
    user_id = create_resp.json()["id"]

    # 2. Promote the user to superuser
    # Note: The spec requires authentication for this operation.
    # We log in as the newly created user to obtain a token.
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": unique_email, "password": password},
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    patch_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json={"is_superuser": True},
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert patch_resp.status_code == 200, f"Promoting to superuser failed: {patch_resp.text}"

    # 3. Attempt to delete own account
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    # The spec only documents a 200 success response for this operation.
    # A conforming service should not return 200 for a superuser attempting to delete themselves.
    assert delete_resp.status_code != 200, (
        f"Superuser was able to delete own account (status {delete_resp.status_code})"
    )

    # 4. Verify the user still exists
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"User still exists check failed: {get_resp.text}"
    user_data = get_resp.json()
    # Confirm that the user is still a superuser
    assert user_data.get("is_superuser") is True, "User should remain a superuser after failed deletion"
    # Confirm that the email matches the one we created
    assert user_data.get("email") == unique_email, "Email mismatch after failed deletion"
    # Note: The spec does not define the exact error code for a forbidden deletion,
    # so we only assert that the status code is not 200.
