import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"

def test_missing_title_validation_error():
    # Generate unique user credentials
    unique_id = uuid.uuid4().hex
    email = f"{unique_id}@example.com"
    password = "Password123!"

    # 1. Register a new user
    register_payload = {"email": email, "password": password}
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        timeout=20,
    )
    # Expect a 200 OK on successful registration
    assert register_resp.status_code == 200, (
        f"Expected 200 on registration, got {register_resp.status_code}. "
        f"Response: {register_resp.text}"
    )

    # 2. Login to obtain an access token
    login_payload = {"email": email, "password": password}
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=20,
    )
    # Expect a 200 OK on successful login
    assert login_resp.status_code == 200, (
        f"Expected 200 on login, got {login_resp.status_code}. "
        f"Response: {login_resp.text}"
    )
    login_json = login_resp.json()
    # The response should contain an access token
    assert "accessToken" in login_json, (
        "Login response missing 'accessToken' field."
    )
    access_token = login_json["accessToken"]
    assert isinstance(access_token, str) and access_token, (
        "Access token is not a non-empty string."
    )
    # Optional: verify token type if present
    if "tokenType" in login_json:
        assert login_json["tokenType"] == "Bearer", (
            f"Expected tokenType 'Bearer', got {login_json['tokenType']}."
        )

    # 3. Attempt to create a todo with an empty title field
    headers = {"Authorization": f"Bearer {access_token}"}
    # Empty JSON body to simulate missing title
    todo_payload = {}
    todo_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=headers,
        timeout=20,
    )
    # Expect a 400 Bad Request due to validation error
    assert todo_resp.status_code == 400, (
        f"Expected 400 on creating todo with missing title, got {todo_resp.status_code}. "
        f"Response: {todo_resp.text}"
    )
    todo_json = todo_resp.json()
    # The response should contain a ValidationProblemDetails structure
    assert "errors" in todo_json, (
        "Response JSON missing 'errors' field for validation errors."
    )
    errors = todo_json["errors"]
    # The 'title' field should be listed in the errors
    assert "title" in errors, (
        "Validation errors do not include 'title' field."
    )
    title_errors = errors["title"]
    # The error message should indicate that the title is required
    # The exact wording is specified in the requirement
    required_message = "The Title field is required."
    assert isinstance(title_errors, list), (
        f"Expected list of error messages for 'title', got {type(title_errors)}."
    )
    assert required_message in title_errors, (
        f"Expected error message '{required_message}' for missing title, "
        f"got {title_errors}."
    )
    # Optional: verify that the response status field matches the HTTP status
    if "status" in todo_json:
        assert todo_json["status"] == 400, (
            f"Expected 'status' field to be 400, got {todo_json['status']}."
        )
    # Optional: verify that the response content type is application/json
    content_type = todo_resp.headers.get("Content-Type", "")
    assert "application/json" in content_type, (
        f"Expected Content-Type to include 'application/json', got '{content_type}'."
    )
    # End of test: all assertions passed, requirement satisfied.
