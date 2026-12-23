import uuid
import pytest
import requests

# Base URL of the service under test
BASE_URL = "http://127.0.0.1:8000"

# Endpoints (assumed based on common REST conventions)
POSTS_ENDPOINT = f"{BASE_URL}/posts"

# Placeholder credentials for two distinct users.
# Adjust the authentication method and credentials as required by the actual service.
USER_A = ("user_a", "password_a")  # Author of the post
USER_B = ("user_b", "password_b")  # Non-author attempting deletion

# Timeout for each HTTP request (seconds)
REQUEST_TIMEOUT = 20


def test_delete_post_not_author_forbidden():
    """
    Verify that attempting to delete a post by a user who is not the author
    results in an HTTP 403 Forbidden response.
    """
    # Create a unique post title and content to avoid collisions
    unique_id = str(uuid.uuid4())
    post_payload = {
        "title": f"Test Post {unique_id}",
        "content": "This is a test post used for deletion permission testing."
    }

    # Create the post as USER_A (the author)
    create_resp = requests.post(
        POSTS_ENDPOINT,
        json=post_payload,
        auth=USER_A,
        timeout=REQUEST_TIMEOUT
    )

    # Accept any 2xx success code for post creation
    assert 200 <= create_resp.status_code < 300, (
        f"Post creation failed with status code {create_resp.status_code}: {create_resp.text}"
    )

    # Extract the post ID from the response
    try:
        post_id = create_resp.json()["id"]
    except (ValueError, KeyError) as exc:
        pytest.fail(f"Failed to parse post ID from creation response: {exc}")

    # Attempt to delete the post as USER_B (non-author)
    delete_resp = requests.delete(
        f"{POSTS_ENDPOINT}/{post_id}",
        auth=USER_B,
        timeout=REQUEST_TIMEOUT
    )

    # The system should respond with HTTP 403 Forbidden
    assert delete_resp.status_code == 403, (
        f"Expected 403 Forbidden when deleting a post as non-author, "
        f"but got {delete_resp.status_code}: {delete_resp.text}"
    )

    # Note: The test does not assert any other behavior (e.g., response body)
    # because the requirement only specifies the status code for this scenario.

# ------------------------------------------------------------------
# Uncertainties and assumptions:
# 1. Authentication: The test assumes HTTP Basic Auth with username/password.
#    If the service uses a different scheme (e.g., Bearer tokens), adjust the
#    `auth` parameter accordingly.
# 2. Endpoint paths: The test assumes the post creation endpoint is
#    POST /posts and deletion endpoint is DELETE /posts/{id}. Modify if the
#    actual API uses different paths.
# 3. Response payload: The test expects the creation response JSON to contain
#    an "id" field. If the service uses a different field name, update the
#    extraction logic.
# 4. Success codes: The test accepts any 2xx status code for post creation,
#    as the requirement does not specify a particular success code.
# ------------------------------------------------------------------
