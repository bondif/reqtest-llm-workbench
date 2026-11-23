import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request


def test_multiple_comments_persistence():
    """
    Test that a user can create an article and add multiple comments,
    and that the comments are persisted correctly with unique IDs and
    preserved bodies.
    """
    # 1. Create a new user
    create_user_url = f"{BASE_URL}/users"
    user_payload = {
        "user": {
            "username": "multicommentuser1",
            "email": "multicommentuser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(create_user_url, json=user_payload, timeout=TIMEOUT)
    assert resp.status_code == 201, f"User creation failed: {resp.status_code} {resp.text}"
    user_data = resp.json()
    token = user_data["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # 2. Create an article
    create_article_url = f"{BASE_URL}/articles"
    article_payload = {
        "article": {
            "title": "Multi Comment Article",
            "description": "Test article",
            "body": "This is a test article body.",
            "tagList": [],
        }
    }
    resp = requests.post(
        create_article_url, json=article_payload, headers=auth_headers, timeout=TIMEOUT
    )
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.status_code} {resp.text}"
    article = resp.json()
    slug = article["slug"]

    # 3. Add three comments
    comment_bodies = ["First comment", "Second comment", "Third comment"]
    for body in comment_bodies:
        comment_url = f"{BASE_URL}/articles/{slug}/comments"
        comment_payload = {"comment": {"body": body}}
        resp = requests.post(
            comment_url, json=comment_payload, headers=auth_headers, timeout=TIMEOUT
        )
        assert resp.status_code in (200, 201), f"Comment creation failed for body '{body}': {resp.status_code} {resp.text}"

    # 4. Retrieve comments
    get_comments_url = f"{BASE_URL}/articles/{slug}/comments"
    resp = requests.get(get_comments_url, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get comments failed: {resp.status_code} {resp.text}"
    comments_data = resp.json()
    assert "comments" in comments_data, "Response missing 'comments' key"
    comments = comments_data["comments"]
    assert len(comments) == 3, f"Expected 3 comments, got {len(comments)}"

    # 5. Verify each comment has a unique id
    ids = [c.get("id") for c in comments]
    assert None not in ids, "Comment missing 'id'"
    assert len(set(ids)) == 3, f"Duplicate comment ids found: {ids}"

    # 6. Verify comment bodies are preserved correctly
    bodies = [c.get("body") for c in comments]
    assert None not in bodies, "Comment missing 'body'"
    assert set(bodies) == set(comment_bodies), f"Comment bodies mismatch: expected {comment_bodies}, got {bodies}"
