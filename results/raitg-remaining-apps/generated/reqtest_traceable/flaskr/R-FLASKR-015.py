import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def session():
    """Create a requests session for the test."""
    return requests.Session()


def test_create_post_redirect_and_insertion(session):
    """
    Test that a logged-in user can create a post and is redirected to the home page.

    This test assumes the following:
    - The service provides a /login endpoint that accepts JSON payload
      {"username": "...", "password": "..."} and returns a 200 status code
      with a session cookie.
    - The service provides a /create endpoint that accepts JSON payload
      {"title": "...", "body": "..."} and redirects to "/" on success.
    - The service provides a /posts endpoint that returns a JSON array of
      posts, each containing at least "title", "body", and "author" fields.
    """
    # 1. Log in as a known test user.
    login_url = f"{BASE_URL}/login"
    login_payload = {"username": "testuser", "password": "testpass"}
    login_resp = session.post(login_url, json=login_payload, timeout=20)
    assert login_resp.status_code == 200, (
        f"Login failed with status {login_resp.status_code}"
    )
    # Ensure a session cookie was set.
    assert session.cookies, "No session cookie set after login"

    # 2. Create a new post with unique data.
    unique_id = str(uuid.uuid4())
    title = f"Test Title {unique_id}"
    body = f"Test Body {unique_id}"
    create_url = f"{BASE_URL}/create"
    create_payload = {"title": title, "body": body}
    # Do not follow redirects automatically to inspect the redirect response.
    create_resp = session.post(
        create_url, json=create_payload, timeout=20, allow_redirects=False
    )
    # The requirement specifies a redirect to "/", so accept any redirect status code.
    assert create_resp.status_code in (
        301,
        302,
        303,
        307,
        308,
    ), f"Create did not redirect, status {create_resp.status_code}"
    location = create_resp.headers.get("Location")
    assert location == "/", f"Redirect location is not '/', got {location}"

    # 3. Verify that the new post appears in the posts list.
    posts_url = f"{BASE_URL}/posts"
    posts_resp = session.get(posts_url, timeout=20)
    assert posts_resp.status_code == 200, (
        f"Posts endpoint returned {posts_resp.status_code}"
    )
    posts = posts_resp.json()
    # Search for the post we just created.
    found = False
    for post in posts:
        if post.get("title") == title and post.get("body") == body:
            # Check that the author matches the logged-in user.
            assert post.get("author") == "testuser", (
                f"Post author mismatch: {post.get('author')}"
            )
            found = True
            break
    assert found, "Created post not found in posts list"
