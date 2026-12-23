import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture
def create_post():
    """Create a new post and return its ID, title, and body."""
    title = f"Test Title {uuid.uuid4()}"
    body = f"Test Body {uuid.uuid4()}"
    payload = {"title": title, "body": body}
    response = requests.post(
        f"{BASE_URL}/posts",
        json=payload,
        timeout=TIMEOUT,
    )
    # Accept any 2xx success code
    assert response.status_code // 100 == 2, f"Unexpected status code {response.status_code} on post creation"
    data = response.json()
    # The service is expected to return the created post with an ID
    assert "id" in data, "Response JSON does not contain 'id'"
    return data["id"], title, body


def test_update_form_prefills_title_and_body(create_post):
    """
    The system shall pre-fill the update form with the existing post's title and body.
    """
    post_id, original_title, original_body = create_post

    # The endpoint for retrieving the update form is assumed to be /posts/{id}/edit.
    # This may differ in the actual implementation; adjust the path accordingly if needed.
    edit_url = f"{BASE_URL}/posts/{post_id}/edit"
    response = requests.get(edit_url, timeout=TIMEOUT)

    # Accept any 2xx success code
    assert response.status_code // 100 == 2, f"Unexpected status code {response.status_code} on edit form retrieval"

    data = response.json()

    # The response should contain the pre-filled title and body
    assert "title" in data, "Edit form response JSON does not contain 'title'"
    assert "body" in data, "Edit form response JSON does not contain 'body'"

    # Verify that the pre-filled values match the original post
    assert data["title"] == original_title, "Pre-filled title does not match original title"
    assert data["body"] == original_body, "Pre-filled body does not match original body"
