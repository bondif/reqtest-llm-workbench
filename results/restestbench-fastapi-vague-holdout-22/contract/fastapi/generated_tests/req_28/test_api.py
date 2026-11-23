import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_superuser_creates_and_retrieves_users():
    # Superuser credentials
    superuser_email = "admin@example.com"
    superuser_password = "password123"

    # 1. Login as superuser to obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": superuser_email,
        "password": superuser_password
    }
    login_response = requests.post(
        login_url,
        data=login_payload,
        timeout=TIMEOUT
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    login_json = login_response.json()
    assert "access_token" in login_json, "Login response missing access_token"
    access_token = login_json["access_token"]
    auth_header = {"Authorization": f"Bearer {access_token}"}

    # 2. Create two random users
    create_user_url = f"{BASE_URL}/api/v1/private/users/"
    created_user_ids = []
    created_user_emails = []

    for _ in range(2):
        # Generate unique email and full_name
        unique_id = uuid.uuid4()
        email = f"{unique_id}@example.com"
        full_name = str(uuid.uuid4())  # full_name can be null per spec, but we provide a string
        password = "TestPass123!"

        create_payload = {
            "email": email,
            "password": password,
            "full_name": full_name
        }

        create_response = requests.post(
            create_user_url,
            json=create_payload,
            headers=auth_header,
            timeout=TIMEOUT
        )
        assert create_response.status_code == 200, f"Create user failed with status {create_response.status_code}"
        create_json = create_response.json()
        # Assert that the response contains the expected fields
        assert "email" in create_json, "Create response missing email"
        assert "id" in create_json, "Create response missing id"
        assert create_json["email"] == email, "Returned email does not match requested email"
        # The id should be a string (UUID format per spec)
        assert isinstance(create_json["id"], str), "User id is not a string"

        created_user_ids.append(create_json["id"])
        created_user_emails.append(email)

    # 3. Retrieve all users
    get_users_url = f"{BASE_URL}/api/v1/users/"
    get_response = requests.get(
        get_users_url,
        headers=auth_header,
        timeout=TIMEOUT
    )
    assert get_response.status_code == 200, f"Get users failed with status {get_response.status_code}"
    get_json = get_response.json()
    # Assert that the response contains 'data' and 'count'
    assert "data" in get_json, "Get users response missing 'data'"
    assert "count" in get_json, "Get users response missing 'count'"
    assert isinstance(get_json["data"], list), "'data' is not a list"
    assert isinstance(get_json["count"], int), "'count' is not an integer"
    # The count should match the length of the data list
    assert get_json["count"] == len(get_json["data"]), "Count does not match number of data items"
    # There should be at least two users (the ones we just created)
    assert get_json["count"] >= 2, "Less than two users returned"

    # Verify that the two created users are present in the list
    returned_emails = {user.get("email") for user in get_json["data"] if "email" in user}
    for email in created_user_emails:
        assert email in returned_emails, f"Created user email {email} not found in retrieved users"

    # Verify that each user entry contains an 'id' field and that it is a string
    for user in get_json["data"]:
        assert "id" in user, "User entry missing 'id'"
        assert isinstance(user["id"], str), "User id is not a string"

    # Optional: Verify that the returned users include the created users' ids
    returned_ids = {user.get("id") for user in get_json["data"] if "id" in user}
    for uid in created_user_ids:
        assert uid in returned_ids, f"Created user id {uid} not found in retrieved users"

    # The test passes if all assertions succeed
    # Note: The spec allows any 2xx success code; we specifically check for 200 as documented
    # for these operations. If the service returns a different 2xx code, the test would fail,
    # indicating a deviation from the documented behavior.
