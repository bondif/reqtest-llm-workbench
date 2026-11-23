import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def get_superuser_token() -> str:
    """
    Authenticate as the existing superuser and return the access token.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {"username": "admin@example.com", "password": "password123"}
    response = requests.post(login_url, data=payload, timeout=TIMEOUT)

    # The login endpoint should return 200 on success
    assert response.status_code == 200, f"Login failed with status {response.status_code}"
    token_data = response.json()

    # The response must contain an access_token
    assert "access_token" in token_data, "Response JSON missing 'access_token'"
    token = token_data["access_token"]
    assert isinstance(token, str) and token, "Access token is not a non-empty string"

    # The token_type should be 'bearer' by default
    token_type = token_data.get("token_type", "bearer")
    assert token_type == "bearer", f"Unexpected token_type: {token_type}"

    return token


def test_delete_nonexistent_user():
    """
    Authenticate as superuser, attempt to delete a user with a random UUID that does not exist,
    and verify that the service responds with 404 and the expected error message.
    """
    # Obtain a valid access token
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Generate a random UUID that is unlikely to exist in the system
    random_user_id = str(uuid.uuid4())

    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    delete_response = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)

    # The service should respond with 404 Not Found for a non-existent user
    assert delete_response.status_code == 404, (
        f"Expected status 404 for non-existent user, got {delete_response.status_code}"
    )

    # The response should be JSON
    content_type = delete_response.headers.get("Content-Type", "")
    assert "application/json" in content_type, f"Unexpected Content-Type: {content_type}"

    delete_json = delete_response.json()
    assert isinstance(delete_json, dict), "Response JSON is not a dictionary"

    # The JSON must contain a 'detail' field with the exact message
    assert "detail" in delete_json, "Response JSON missing 'detail' field"
    assert delete_json["detail"] == "User not found", (
        f"Unexpected detail message: {delete_json['detail']}"
    )
    assert isinstance(delete_json["detail"], str), "'detail' field is not a string"

    # Additional sanity checks (not strictly required by the spec but useful for debugging)
    # Ensure no other unexpected keys are present
    # (If the service returns additional keys, this assertion may need to be relaxed)
    # assert set(delete_json.keys()) == {"detail"}, "Unexpected keys in response JSON"

    # Note: The OpenAPI spec does not document a 404 response for this endpoint,
    # but the requirement explicitly expects a 404 with a specific message.
    # If the service deviates from this expectation, the test will fail.
