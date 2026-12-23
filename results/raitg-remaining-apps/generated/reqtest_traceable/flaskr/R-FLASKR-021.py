import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The OpenAPI specification is empty, so the following assumptions are made:
# 1. POST /posts creates a new post and returns a 2xx status code with a JSON body containing an "id" field.
# 2. POST /<id>/delete deletes the post and responds with a 3xx redirect to the root path "/".
# 3. GET /<id> returns 404 Not Found after the post has been deleted.
# 4. No authentication is required for these operations (the requirement mentions "by the post's author" but the API
#    does not expose any authentication mechanism in the provided spec).

@pytest.fixture
def create_post():
    """Create a unique post and return its ID."""
    title = f"test-post-{uuid.uuid4()}"
    payload = {
        "title": title,
        "content": "This is a test post.",
        "author": "test_author"
    }
    response = requests.post(
        f"{BASE_URL}/posts",
        json=payload,
        timeout=20
    )
    # Accept any documented 2xx success code
    assert 200 <= response.status_code < 300, f"Post creation failed with status {response.status_code}"
    try:
        post_id = response.json()["id"]
    except (ValueError, KeyError):
        # If the response body is not JSON or lacks an "id" field, try to extract from Location header
        location = response.headers.get("Location")
        if location:
            # Assume the location ends with the post ID
            post_id = location.rstrip("/").split("/")[-1]
        else:
            pytest.fail("Unable to determine post ID from creation response")
    return post_id

def test_delete_post_by_author(create_post):
    post_id = create_post

    # Issue the delete request as the post's author (no auth assumed)
    delete_response = requests.post(
        f"{BASE_URL}/{post_id}/delete",
        timeout=20,
        allow_redirects=False  # Capture the redirect response directly
    )

    # The system should respond with a 3xx redirect to "/"
    assert 300 <= delete_response.status_code < 400, (
        f"Delete did not return a redirect status; got {delete_response.status_code}"
    )
    location = delete_response.headers.get("Location")
    assert location is not None, "Delete response missing Location header"
    # Accept both absolute and relative URLs pointing to the root
    assert location == "/" or location.endswith("/"), (
        f"Delete redirect Location is not '/' as expected; got {location}"
    )

    # Verify that the post row has been removed
    get_response = requests.get(
        f"{BASE_URL}/{post_id}",
        timeout=20
    )
    assert get_response.status_code == 404, (
        f"Post still exists after deletion; GET returned {get_response.status_code}"
    )
