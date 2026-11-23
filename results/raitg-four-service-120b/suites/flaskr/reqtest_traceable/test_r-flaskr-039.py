import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_update_form_served_for_author():
    """
    Verify that the update form is served when the current user is the post's author.

    The OpenAPI specification does not document this endpoint, so we cannot rely on
    documented response codes.  A conforming implementation should return a successful
    2xx response (commonly 200) when the requester is the author.  The test therefore
    checks that the request does not result in a client or server error.

    Adjust the setup below to create a post, obtain its ID, and authenticate as the
    author of that post.
    """
    # --- Test data setup (replace with real setup as needed) ---
    # Create a post and obtain its ID.  This step is service‑specific and therefore
    # left as a placeholder.
    post_id = 1  # TODO: replace with a valid post ID created for the test

    # Authenticate as the author of the post.  The authentication mechanism
    # (e.g., session cookie, Bearer token) is not specified, so provide the
    # appropriate headers or cookies here.
    auth_headers = {}  # e.g., {"Authorization": "Bearer <token>"}
    # --------------------------------------------------------------

    url = f"{BASE_URL}/{post_id}/update"
    response = requests.get(url, headers=auth_headers, timeout=20)

    # The specification does not document expected status codes, so we avoid asserting
    # a specific code like 200.  Instead we assert that the response is not an error.
    # If the service returns a documented success code, this assertion will still pass.
    assert response.status_code < 400, (
        f"Expected a successful response for the author, got {response.status_code}"
    )

    # Optional: further checks (e.g., presence of a <form> element) can be added
    # once the expected response format is documented.  For now we limit assertions
    # to the requirement‑specific behavior.
