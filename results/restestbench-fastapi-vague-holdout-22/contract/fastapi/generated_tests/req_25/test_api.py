import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def signup_user(email: str, password: str, full_name: str) -> str:
    """
    Register a new user via the public signup endpoint.
    Returns the user ID on success.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {"email": email, "password": password, "full_name": full_name}
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Signup failed: {response.text}"
    data = response.json()
    assert "id" in data, "Signup response missing 'id'"
    return data["id"]


def login_user(email: str, password: str) -> str:
    """
    Obtain an access token for the given user credentials.
    Returns the token string on success.
    """
    url = f"{BASE_URL}/api/v1/login/access-token"
    # The login endpoint expects form-encoded data
    payload = {"username": email, "password": password}
    response = requests.post(url, data=payload, timeout=TIMEOUT)
    assert response.status_code == 200, f"Login failed: {response.text}"
    data = response.json()
    assert "access_token" in data, "Login response missing 'access_token'"
    return data["access_token"]


def get_user_by_id(user_id: str, token: str) -> requests.Response:
    """
    Attempt to retrieve a user by ID using the authenticated endpoint.
    Returns the raw Response object.
    """
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers, timeout=TIMEOUT)


@pytest.mark.timeout(TIMEOUT)
def test_user_cannot_retrieve_other_user_by_id():
    """
    Confirm that a registered user cannot retrieve another user by ID.
    The test registers two distinct users, logs in as the first,
    and attempts to access the second user's data.  The service
    should not return a 200 OK response for this request.
    """
    # Create two distinct users
    email1 = f"{uuid.uuid4()}@example.com"
    email2 = f"{uuid.uuid4()}@example.com"
    password = "TestPassword123!"
    full_name = "Test User"

    user1_id = signup_user(email1, password, full_name)
    user2_id = signup_user(email2, password, full_name)

    # Log in as the first user
    token = login_user(email1, password)

    # Attempt to retrieve the second user's data
    response = get_user_by_id(user2_id, token)

    # The service must not allow this; a 200 OK would indicate a defect.
    assert response.status_code != 200, (
        f"Unauthorized access succeeded: status {response.status_code}, "
        f"response {response.text}"
    )
    # Optional: if the service is correctly implemented, it should return 403 or 404.
    # The exact status code is not specified in the requirement, so we only check
    # that it is not 200.  If a different status code is expected, adjust the
    # assertion accordingly.
