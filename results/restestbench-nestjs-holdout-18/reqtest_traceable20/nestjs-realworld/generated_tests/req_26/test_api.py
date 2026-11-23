import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

USER_DATA = {
    "username": "multicommentuser1",
    "email": "multicommentuser1@test.com",
    "password": "pass123",
}

ARTICLE_DATA = {
    "title": "Multi Comment Article",
    "description": "A test article for comment persistence",
    "body": "This article is used to test comment creation and retrieval.",
}

COMMENT_BODIES = ["First comment", "Second comment", "Third comment"]


def test_comment_creation_and_persistence():
    # 1. Create a new user
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": USER_DATA},
        timeout=TIMEOUT,
    )
    assert resp.status_code in (200, 201), f"User creation failed: {resp.status_code}"
    user_resp = resp.json()
    assert "user" in user_resp, "User response missing 'user' key"
    assert "token" in user_resp["user"], "User response missing 'token'"
    token = user_resp["user"]["token"]
    auth_header = {"Authorization": f"Token {token}"}

    # 2. Create an article
    resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": ARTICLE_DATA},
        headers={"Content-Type": "application/json", **auth_header},
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code}"
    article_resp = resp.json()
    assert "slug" in article_resp, "Article response missing 'slug'"
    slug = article_resp["slug"]

    # 3. Add three comments to the article
    for body in COMMENT_BODIES:
        resp = requests.post(
            f"{BASE_URL}/articles/{slug}/comments",
            json={"comment": {"body": body}},
            headers={"Content-Type": "application/json", **auth_header},
            timeout=TIMEOUT,
        )
        assert resp.status_code in (200, 201), f"Comment creation failed: {resp.status_code}"
        comment_resp = resp.json()
        # The response contains the article with embedded comments; we don't need to inspect it here.

    # 4. Retrieve comments for the article
    resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments",
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"Get comments failed: {resp.status_code}"
    comments_resp = resp.json()
    assert "comments" in comments_resp, "Get comments response missing 'comments' key"
    comments = comments_resp["comments"]

    # 5. Verify that exactly three comments are returned
    assert len(comments) == 3, f"Expected 3 comments, got {len(comments)}"

    # 6. Verify each comment has a unique id and the body is preserved
    seen_ids = set()
    seen_bodies = set()
    for comment in comments:
        # Each comment must have an integer id
        assert "id" in comment, "Comment missing 'id'"
        assert isinstance(comment["id"], int), f"Comment id is not int: {comment['id']}"
        seen_ids.add(comment["id"])

        # Each comment must have a body that matches one of the expected bodies
        assert "body" in comment, "Comment missing 'body'"
        body = comment["body"]
        assert body in COMMENT_BODIES, f"Unexpected comment body: {body}"
        seen_bodies.add(body)

        # Each comment must have an author with the correct username
        assert "author" in comment, "Comment missing 'author'"
        assert "username" in comment["author"], "Author missing 'username'"
        assert comment["author"]["username"] == USER_DATA["username"], (
            f"Comment author username mismatch: expected {USER_DATA['username']}, "
            f"got {comment['author']['username']}"
        )

    # 7. Ensure all comment ids are unique
    assert len(seen_ids) == 3, f"Duplicate comment ids found: {seen_ids}"

    # 8. Ensure all expected bodies are present
    assert seen_bodies == set(COMMENT_BODIES), (
        f"Comment bodies mismatch: expected {set(COMMENT_BODIES)}, got {seen_bodies}"
    )
