import uuid
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_update_post_by_author():
    """
    Test that a post can be updated by its author and the system redirects to '/'.
    """
    # Create a new post.  Uncertainty: the service must expose POST /posts
    # and return a JSON object containing the new post's id.
    title = f"Test Title {uuid.uuid4()}"
    body = f"Test Body {uuid.uuid4()}"
    create_resp = requests.post(
        f"{BASE_URL}/posts",
        json={"title": title, "body": body},
        timeout=20
    )
    assert create_resp.status_code == 201, (
        f"Expected 201 Created when creating a post, got {create_resp.status_code}"
    )
    post_id = create_resp.json().get("id")
    assert post_id is not None, "Post creation response did not contain an 'id' field"

    # Update the post.  The request must be made by the author; we assume no auth is required.
    new_title = f"Updated Title {uuid.uuid4()}"
    new_body = f"Updated Body {uuid.uuid4()}"
    update_resp = requests.post(
        f"{BASE_URL}/{post_id}/update",
        json={"title": new_title, "body": new_body},
        timeout=20,
        allow_redirects=False  # capture the redirect status code
    )

    # The system should redirect to '/' after a successful update.
    assert update_resp.status_code == 302, (
        f"Expected 302 Redirect after update, got {update_resp.status_code}"
    )
    assert update_resp.headers.get("Location") == "/", (
        f"Expected redirect location '/', got {update_resp.headers.get('Location')}"
    )

    # Retrieve the post to verify that the title and body were updated.
    get_resp = requests.get(f"{BASE_URL}/{post_id}", timeout=20)
    assert get_resp.status_code == 200, (
        f"Expected 200 OK when retrieving the post, got {get_resp.status_code}"
    )
    post_data = get_resp.json()
    assert post_data.get("title") == new_title, (
        f"Post title was not updated: expected '{new_title}', got '{post_data.get('title')}'"
    )
    assert post_data.get("body") == new_body, (
        f"Post body was not updated: expected '{new_body}', got '{post_data.get('body')}'"
    )
