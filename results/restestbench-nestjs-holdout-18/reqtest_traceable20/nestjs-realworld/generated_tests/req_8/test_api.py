import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

@pytest.fixture(scope="module")
def auth_token():
    """Create a user and return an authentication token."""
    session = requests.Session()
    user_payload = {
        "user": {
            "username": "delcommentuser1",
            "email": "delcommentuser1@test.com",
            "password": "pass123"
        }
    }
    # Attempt to register the user
    resp = session.post(
        f"{BASE_URL}/users",
        json=user_payload,
        timeout=TIMEOUT
    )
    if resp.status_code in (200, 201):
        token = resp.json()["user"]["token"]
    elif resp.status_code == 422:
        # User already exists; login instead
        login_payload = {
            "user": {
                "email": "delcommentuser1@test.com",
                "password": "pass123"
            }
        }
        login_resp = session.post(
            f"{BASE_URL}/users/login",
            json=login_payload,
            timeout=TIMEOUT
        )
        login_resp.raise_for_status()
        token = login_resp.json()["user"]["token"]
    else:
        resp.raise_for_status()
    return token

def test_delete_comment(auth_token):
    session = requests.Session()
    session.headers.update({
        "Authorization": f"Token {auth_token}",
        "Content-Type": "application/json"
    })

    # 1. Create an article
    article_payload = {
        "article": {
            "title": "Delete Comment Test",
            "description": "Testing comment deletion",
            "body": "This is a test article."
        }
    }
    article_resp = session.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        timeout=TIMEOUT
    )
    assert article_resp.status_code in (200, 201), f"Article creation failed: {article_resp.status_code}"
    article_data = article_resp.json()
    slug = article_data["slug"]
    assert slug, "Slug not returned in article creation response"

    # 2. Create a comment on the article
    comment_payload = {
        "comment": {
            "body": "Comment to delete"
        }
    }
    comment_resp = session.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json=comment_payload,
        timeout=TIMEOUT
    )
    assert comment_resp.status_code in (200, 201), f"Comment creation failed: {comment_resp.status_code}"
    comment_data = comment_resp.json()
    comments = comment_data["article"]["comments"]
    assert len(comments) == 1, "Expected exactly one comment after creation"
    comment_id = comments[0]["id"]
    assert comment_id is not None, "Comment ID not returned"

    # 3. Verify the article has 1 comment
    get_comments_resp = session.get(
        f"{BASE_URL}/articles/{slug}/comments",
        timeout=TIMEOUT
    )
    assert get_comments_resp.status_code == 200, f"Fetching comments failed: {get_comments_resp.status_code}"
    get_comments_data = get_comments_resp.json()
    fetched_comments = get_comments_data["comments"]
    assert len(fetched_comments) == 1, "Article should have exactly one comment"
    assert fetched_comments[0]["body"] == "Comment to delete", "Comment body mismatch"

    # 4. Delete the comment
    delete_resp = session.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}",
        timeout=TIMEOUT
    )
    assert delete_resp.status_code == 200, f"Comment deletion failed: {delete_resp.status_code}"

    # 5. Verify the comment is removed
    post_delete_comments_resp = session.get(
        f"{BASE_URL}/articles/{slug}/comments",
        timeout=TIMEOUT
    )
    assert post_delete_comments_resp.status_code == 200, f"Fetching comments after deletion failed: {post_delete_comments_resp.status_code}"
    post_delete_comments_data = post_delete_comments_resp.json()
    post_delete_comments = post_delete_comments_data["comments"]
    # The comments array should be empty or not contain the deleted comment body
    assert all(c["body"] != "Comment to delete" for c in post_delete_comments), "Deleted comment still present"
    # If the array is empty, the assertion above still passes
    assert len(post_delete_comments) == 0 or len(post_delete_comments) == 1, "Unexpected number of comments after deletion"
    if len(post_delete_comments) == 1:
        # If one comment remains, ensure it's not the deleted one
        assert post_delete_comments[0]["body"] != "Comment to delete", "Deleted comment still present after deletion"
