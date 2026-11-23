import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:5000"
TIMEOUT = 20  # seconds


def test_update_todo_is_complete_and_title():
    """
    Test the flow of registering a user, logging in, creating a todo,
    updating it, and verifying the updated state.
    """

    # ------------------------------------------------------------------
    # 1. Register a new user
    # ------------------------------------------------------------------
    register_url = f"{BASE_URL}/users/register"
    unique_email = f"test-{uuid.uuid4().hex}@example.com"
    register_payload = {"email": unique_email, "password": "Password123!"}
    # No Authorization header should be sent for registration
    register_resp = requests.post(
        register_url,
        json=register_payload,
        timeout=TIMEOUT,
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"
    # The spec does not define a response body for registration; no further checks

    # ------------------------------------------------------------------
    # 2. Login to obtain an access token
    # ------------------------------------------------------------------
    login_url = f"{BASE_URL}/users/login"
    login_payload = {"email": unique_email, "password": "Password123!"}
    login_resp = requests.post(
        login_url,
        json=login_payload,
        timeout=TIMEOUT,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    # The spec defines tokenType and accessToken; we assert their presence
    assert "accessToken" in login_data, "accessToken missing in login response"
    assert "tokenType" in login_data, "tokenType missing in login response"
    access_token = login_data["accessToken"]
    token_type = login_data["tokenType"]
    # The tokenType is expected to be 'Bearer' but the spec only says string
    # We construct the Authorization header accordingly
    auth_header = {"Authorization": f"{token_type} {access_token}"}

    # ------------------------------------------------------------------
    # 3. Create a new todo with title 'Original Todo'
    # ------------------------------------------------------------------
    create_url = f"{BASE_URL}/todos"
    create_payload = {"title": "Original Todo"}
    create_resp = requests.post(
        create_url,
        json=create_payload,
        headers=auth_header,
        timeout=TIMEOUT,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo_data = create_resp.json()
    # The response must contain id, title, and isComplete
    assert "id" in todo_data, "Todo ID missing in creation response"
    assert "title" in todo_data, "Todo title missing in creation response"
    assert "isComplete" in todo_data, "Todo isComplete missing in creation response"
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int), "Todo ID is not an integer"
    assert todo_data["title"] == "Original Todo", "Todo title mismatch after creation"
    # The spec does not specify default value for isComplete; we assume false
    assert todo_data["isComplete"] is False, "Todo isComplete should be False after creation"

    # ------------------------------------------------------------------
    # 4. Update the todo: set isComplete=true and title='Updated Todo'
    # ------------------------------------------------------------------
    update_url = f"{BASE_URL}/todos/{todo_id}"
    update_payload = {"title": "Updated Todo", "isComplete": True}
    update_resp = requests.put(
        update_url,
        json=update_payload,
        headers=auth_header,
        timeout=TIMEOUT,
    )
    assert update_resp.status_code == 200, f"Todo update failed: {update_resp.text}"
    # The spec does not define a response body for update; we only check status code

    # ------------------------------------------------------------------
    # 5. Retrieve the todo and verify updated fields
    # ------------------------------------------------------------------
    get_url = f"{BASE_URL}/todos/{todo_id}"
    get_resp = requests.get(
        get_url,
        headers=auth_header,
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Todo retrieval failed: {get_resp.text}"
    get_data = get_resp.json()
    # The response must contain id, title, and isComplete
    assert "id" in get_data, "Todo ID missing in get response"
    assert "title" in get_data, "Todo title missing in get response"
    assert "isComplete" in get_data, "Todo isComplete missing in get response"
    assert get_data["id"] == todo_id, "Todo ID mismatch after update"
    assert get_data["title"] == "Updated Todo", "Todo title mismatch after update"
    assert get_data["isComplete"] is True, "Todo isComplete should be True after update"

    # ------------------------------------------------------------------
    # 6. Additional assertions for request correctness
    # ------------------------------------------------------------------
    # Ensure that the Authorization header was present in authenticated requests
    for resp in (create_resp, update_resp, get_resp):
        assert resp.request.headers.get("Authorization") == auth_header["Authorization"], (
            "Missing or incorrect Authorization header in authenticated request"
        )
    # Ensure that the register and login requests did not include Authorization
    for resp in (register_resp, login_resp):
        assert "Authorization" not in resp.request.headers, (
            "Authorization header should not be present in unauthenticated request"
        )
    # Ensure that the request bodies match the spec
    assert register_payload == {"email": unique_email, "password": "Password123!"}, (
        "Register payload does not match spec"
    )
    assert login_payload == {"email": unique_email, "password": "Password123!"}, (
        "Login payload does not match spec"
    )
    assert create_payload == {"title": "Original Todo"}, "Create payload does not match spec"
    assert update_payload == {"title": "Updated Todo", "isComplete": True}, (
        "Update payload does not match spec"
    )
    # The spec does not define any additional fields; we do not assert their presence
    # The test will fail if any of the expected behaviors are not observed
    # End of test
    return
