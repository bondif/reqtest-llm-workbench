import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_author_username_rendered_on_index():
    """
    Test that the author's username is rendered alongside each post on the index page.
    This test creates a unique user and a post by that user, then verifies that the
    username appears in the HTML of the index page.
    """

    # Create a unique user
    username = f"user_{uuid.uuid4().hex[:8]}"
    user_payload = {"username": username, "password": "password123"}
    # NOTE: The exact endpoint for user creation is assumed to be POST /users.
    # If the service uses a different path or requires authentication, this test
    # will need to be adjusted accordingly.
    resp = requests.post(f"{BASE_URL}/users", json=user_payload, timeout=20)
    assert 200 <= resp.status_code < 300, f"User creation failed: {resp.status_code} {resp.text}"

    # Create a post by that user
    post_payload = {
        "title": "Test Post",
        "content": "This is a test post.",
        "author_username": username
    }
    # NOTE: The exact endpoint for post creation is assumed to be POST /posts.
    resp = requests.post(f"{BASE_URL}/posts", json=post_payload, timeout=20)
    assert 200 <= resp.status_code < 300, f"Post creation failed: {resp.status_code} {resp.text}"

    # Retrieve the index page
    # NOTE: The index page is assumed to be at GET /. If the service uses a different
    # path (e.g., /posts), adjust the URL accordingly.
    resp = requests.get(f"{BASE_URL}/", timeout=20)
    assert 200 <= resp.status_code < 300, f"Index page retrieval failed: {resp.status_code} {resp.text}"

    # Verify that the username appears in the response body
    assert username in resp.text, f"Username '{username}' not found in index page content"

    # Optional cleanup: delete the created post and user if the API supports it
    # (Not required for the requirement but helps keep the test environment clean.)
    # Example cleanup (uncomment if supported):
    # requests.delete(f"{BASE_URL}/posts/{post_id}", timeout=20)
    # requests.delete(f"{BASE_URL}/users/{username}", timeout=20)
