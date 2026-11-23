import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def generate_unique_payload():
    """Create a unique title and body for the update request."""
    unique_id = uuid.uuid4()
    return {
        "title": f"Test Title {unique_id}",
        "body": f"Test Body {unique_id}",
    }


@pytest.fixture
def existing_post_id():
    """
    Return an identifier of a post that is known to exist and whose author
    credentials (if any) are valid for the test environment.

    NOTE: The OpenAPI spec does not provide a way to create or discover a post,
    so this fixture assumes that a post with ID 1 is present and owned by the
    test client. Adjust as needed for the actual service.
    """
    return 1


def test_update_post_redirect(existing_post_id):
    """
    Verify that a POST to /<id>/update performed by the post's author with a
    title and body results in a redirect to '/'.

    The test checks:
    - The response status code is a 3xx redirect (as required by the spec).
    - The 'Location' header points to '/'.
    """
    payload = generate_unique_payload()
    url = f"{BASE_URL}/{existing_post_id}/update"

    # Perform the POST without following redirects to inspect the raw response.
    response = requests.post(url, json=payload, timeout=TIMEOUT, allow_redirects=False)

    # Assert that the response is a redirect (any 3xx status code).
    assert 300 <= response.status_code < 400, (
        f"Expected a 3xx redirect status code, got {response.status_code}"
    )

    # Assert that the redirect location is exactly '/' as required.
    location = response.headers.get("Location")
    assert location == "/", f"Expected redirect Location '/' but got '{location}'"
