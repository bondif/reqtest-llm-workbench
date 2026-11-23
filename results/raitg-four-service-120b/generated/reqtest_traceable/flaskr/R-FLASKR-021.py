import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture(scope="module")
def session():
    """Provide a requests session for the tests."""
    with requests.Session() as s:
        yield s


def test_post_delete_redirects_to_root(session):
    """
    The system shall remove the post row and redirect to '/' when POST /<id>/delete
    is issued by the post's author.

    Since the OpenAPI specification does not document the creation or retrieval of
    posts, we cannot programmatically verify that the post row was actually removed.
    The test therefore focuses on the required redirect behavior.
    """
    # Use a unique, unlikely‑to‑exist identifier for the test post.
    test_post_id = "test-delete-12345"

    # Issue the delete request. We disable automatic redirects to inspect the raw response.
    response = session.post(
        f"{BASE_URL}/{test_post_id}/delete",
        timeout=TIMEOUT,
        allow_redirects=False,
    )

    # Assert that the response is a redirect (any 3xx status code is acceptable).
    assert 300 <= response.status_code < 400, (
        f"Expected a 3xx redirect status code, got {response.status_code}"
    )

    # Assert that the Location header points to the root path '/'.
    location = response.headers.get("Location")
    assert location == "/", f"Expected redirect Location '/' but got '{location}'"

    # NOTE: Verification that the post row was actually removed would require a
    # GET endpoint (e.g., GET /{id}) or a list endpoint, which are not documented in
    # the provided OpenAPI spec. If such an endpoint becomes available, an additional
    # assertion should be added here to confirm the post no longer exists.
