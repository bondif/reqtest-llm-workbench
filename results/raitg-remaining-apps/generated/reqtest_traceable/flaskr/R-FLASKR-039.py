import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

# Helper to create a post as a specific user.
def create_post(session: requests.Session, user_id: str, title: str, content: str) -> str:
    """
    Create a post and return its ID.
    Assumes the service accepts a POST to /posts with JSON body containing
    'title' and 'content', and that the current user is identified by the
    'X-User-Id' header. The response is expected to contain the new post's
    ID in JSON under the key 'id'.
    """
    headers = {"X-User-Id": user_id}
    payload = {"title": title, "content": content}
    resp = session.post(f"{BASE_URL}/posts", json=payload, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    # The service may return 201 Created with JSON body containing the ID.
    # If the ID is in the Location header, we can parse it; otherwise use JSON.
    if resp.status_code == 201:
        try:
            return resp.json()["id"]
        except (ValueError, KeyError):
            # Fallback: parse Location header
            location = resp.headers.get("Location")
            if location:
                return location.rstrip("/").split("/")[-1]
    # If the service returns 200 with JSON body containing the ID
    return resp.json()["id"]

# Helper to get the update form for a post as a specific user.
def get_update_form(session: requests.Session, user_id: str, post_id: str) -> requests.Response:
    """
    Retrieve the update form for a post. The current user is identified by
    the 'X-User-Id' header.
    """
    headers = {"X-User-Id": user_id}
    return session.get(f"{BASE_URL}/{post_id}/update", headers=headers, timeout=TIMEOUT)

@pytest.fixture
def session():
    with requests.Session() as s:
        yield s

def test_update_form_served_to_author(session):
    """
    The system shall serve the update form at GET /<id>/update when the current
    user is the post's author.
    """
    # Unique test data
    author_id = str(uuid.uuid4())
    title = f"Test Post {uuid.uuid4()}"
    content = "This is a test post."

    # Create a post as the author
    post_id = create_post(session, author_id, title, content)

    # Retrieve the update form as the same author
    resp = get_update_form(session, author_id, post_id)

    # Traceability: assert that the response is a successful 2xx status code
    assert 200 <= resp.status_code < 300, f"Expected 2xx status, got {resp.status_code}"

    # Traceability: assert that the response contains form-related content
    # (We cannot assert exact form structure without spec, so we check for a common keyword)
    assert "form" in resp.text.lower(), "Response does not contain expected form content"

def test_update_form_not_served_to_non_author(session):
    """
    The system should not serve the update form at GET /<id>/update when the
    current user is not the post's author.
    """
    # Unique test data
    author_id = str(uuid.uuid4())
    non_author_id = str(uuid.uuid4())
    title = f"Test Post {uuid.uuid4()}"
    content = "This is a test post."

    # Create a post as the author
    post_id = create_post(session, author_id, title, content)

    # Attempt to retrieve the update form as a different user
    resp = get_update_form(session, non_author_id, post_id)

    # Traceability: assert that the response is not a successful 2xx status code
    assert not (200 <= resp.status_code < 300), (
        f"Expected non-2xx status for non-author, got {resp.status_code}"
    )

    # Note: The exact status code (e.g., 403 Forbidden or 404 Not Found) is not
    # specified in the requirement, so we only assert that it is not a success code.
