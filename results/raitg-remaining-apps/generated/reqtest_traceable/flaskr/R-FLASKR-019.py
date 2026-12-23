import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

@pytest.fixture
def create_post():
    """
    Create a post authored by user '1' and return its ID.
    """
    # Unique test data
    post_data = {
        "title": "Test Post",
        "content": "This is a test post.",
        "author_id": "1"
    }
    # The endpoint and payload structure may vary; adjust as needed.
    response = requests.post(
        f"{BASE_URL}/posts",
        json=post_data,
        timeout=TIMEOUT
    )
    # Accept any 2xx success code
    assert 200 <= response.status_code < 300, f"Post creation failed: {response.status_code} {response.text}"
    # Assume the response contains the created post's ID in JSON under 'id'
    post_id = response.json().get("id")
    assert post_id is not None, "Response JSON does not contain 'id'"
    return post_id

def test_update_post_not_author_forbidden(create_post):
    """
    The system shall respond with HTTP 403 Forbidden when a user attempts to update a post they did not author.
    """
    post_id = create_post

    # Attempt to update the post as a different user (user '2')
    update_data = {
        "title": "Updated Title",
        "content": "Updated content."
    }
    # The authentication method may vary; here we use a custom header to indicate the user.
    # Adjust the header name and value according to the service's authentication scheme.
    headers = {
        "X-User-Id": "2"
    }
    response = requests.put(
        f"{BASE_URL}/posts/{post_id}",
        json=update_data,
        headers=headers,
        timeout=TIMEOUT
    )

    # Explicit assertion for the requirement
    assert response.status_code == 403, (
        f"Expected 403 Forbidden when updating a post not authored by the user, "
        f"but got {response.status_code}: {response.text}"
    )
    # No other assertions are made to avoid testing undocumented behavior.
