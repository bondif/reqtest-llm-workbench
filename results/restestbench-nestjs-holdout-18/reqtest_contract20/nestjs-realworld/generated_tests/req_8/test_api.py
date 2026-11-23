import pytest
import requests
import time

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds

# NOTE: The OpenAPI specification does not provide an endpoint for creating a user.
# The requirement explicitly asks to create a user, but since the spec lacks a
# /users endpoint, this test assumes that the user 'delcommentuser1' already exists
# in the system with the given password. If the service supports user creation
# via an undocumented endpoint, this test would need to be updated accordingly.

@pytest.fixture(scope="module")
def auth_token():
    """Log in and return the authentication token."""
    login_url = f"{BASE_URL}/users/login"
    payload = {
        "user": {
            "email": "delcommentuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(login_url, json=payload, timeout=TIMEOUT)
    assert resp.status_code in (200, 201), f"Login failed with status {resp.status_code}"
    data = resp.json()
    assert "user" in data, "Login response missing 'user' key"
    assert "token" in data["user"], "Login response missing 'token'"
    return data["user"]["token"]

def test_delete_comment(auth_token):
    headers = {"Authorization": f"Token {auth_token}"}

    # 1. Create an article
    article_url = f"{BASE_URL}/articles"
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Test article for comment deletion",
            "body": "This is a test article body.",
            "tagList": []
        }
    }
    resp = requests.post(article_url, json=article_payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Article creation failed with status {resp.status_code}"
    article_data = resp.json()
    assert "article" in article_data, "Article creation response missing 'article'"
    slug = article_data["article"].get("slug")
    assert slug, "Article slug not returned"

    # 2. Create a comment on the article
    comment_url = f"{BASE_URL}/articles/{slug}/comments"
    comment_payload = {
        "comment": {
            "body": "Comment to delete"
        }
    }
    resp = requests.post(comment_url, json=comment_payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code in (201, 200), f"Comment creation failed with status {resp.status_code}"
    comment_data = resp.json()
    assert "article" in comment_data, "Comment creation response missing 'article'"
    comments = comment_data["article"].get("comments", [])
    assert len(comments) == 1, f"Expected 1 comment after creation, found {len(comments)}"
    comment_id = comments[0].get("id")
    assert comment_id is not None, "Comment ID not returned"

    # 3. Delete the comment
    delete_url = f"{BASE_URL}/articles/{slug}/comments/{comment_id}"
    resp = requests.delete(delete_url, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Comment deletion failed with status {resp.status_code}"
    delete_data = resp.json()
    assert "article" in delete_data, "Delete response missing 'article'"
    # After deletion, the article's comments array should be empty
    deleted_comments = delete_data["article"].get("comments", [])
    assert len(deleted_comments) == 0, f"Expected 0 comments after deletion, found {len(deleted_comments)}"

    # 4. Verify comments via GET
    get_comments_url = f"{BASE_URL}/articles/{slug}/comments"
    resp = requests.get(get_comments_url, timeout=TIMEOUT)
    assert resp.status_code == 200, f"GET comments failed with status {resp.status_code}"
    get_data = resp.json()
    assert "comments" in get_data, "GET comments response missing 'comments'"
    # The comments array should be empty or not contain the deleted comment body
    remaining_comments = get_data["comments"]
    bodies = [c.get("body") for c in remaining_comments]
    assert "Comment to delete" not in bodies, "Deleted comment body still present in comments list"
    # If the array is empty, the test passes; otherwise, ensure no matching body
    assert len(remaining_comments) == 0 or all(b != "Comment to delete" for b in bodies), \
        "Deleted comment still present after GET"

    # Clean up: delete the article (optional, but good practice)
    delete_article_url = f"{BASE_URL}/articles/{slug}"
    resp = requests.delete(delete_article_url, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Article deletion failed with status {resp.status_code}"
    # No content expected in response body for article deletion
    assert resp.content == b"", "Article deletion response should be empty"
