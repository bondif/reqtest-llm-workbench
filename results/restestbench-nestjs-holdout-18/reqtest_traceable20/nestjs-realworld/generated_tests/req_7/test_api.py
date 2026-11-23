import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000"
TIMEOUT = 20

@pytest.fixture(scope="module")
def user_token():
    """Register a new user and return the authentication token."""
    register_url = f"{BASE_URL}/users"
    user_payload = {
        "user": {
            "username": "commentuser1",
            "email": "commentuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(
        register_url,
        json=user_payload,
        timeout=TIMEOUT,
        headers={"Content-Type": "application/json"}
    )
    # The specification allows 201 or 422 for registration.
    # We expect a successful creation (201). If 422, the user already exists.
    if resp.status_code == 422:
        # Attempt to log in to obtain a token.
        login_url = f"{BASE_URL}/users/login"
        login_payload = {
            "user": {
                "email": "commentuser1@test.com",
                "password": "pass123"
            }
        }
        login_resp = requests.post(
            login_url,
            json=login_payload,
            timeout=TIMEOUT,
            headers={"Content-Type": "application/json"}
        )
        assert login_resp.status_code == 200, f"Login failed with status {login_resp.status_code}"
        token = login_resp.json()["user"]["token"]
    else:
        assert resp.status_code == 201, f"User registration failed with status {resp.status_code}"
        token = resp.json()["user"]["token"]
    return token

def test_comment_flow(user_token):
    """Test creating an article, adding a comment, and retrieving comments."""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {user_token}"
    }

    # 1. Create an article
    article_url = f"{BASE_URL}/articles"
    article_payload = {
        "article": {
            "title": "Comment Test Article",
            "description": "A test article for comment functionality",
            "body": "This article is created to test comment creation and retrieval.",
            "tagList": []
        }
    }
    article_resp = requests.post(
        article_url,
        json=article_payload,
        timeout=TIMEOUT,
        headers=headers
    )
    # Accept either 200 or 201 as per the OpenAPI spec
    assert article_resp.status_code in (200, 201), f"Article creation failed with status {article_resp.status_code}"
    article_data = article_resp.json()
    # The article response may be wrapped or unwrapped depending on status code
    if "article" in article_data:
        article = article_data["article"]
    else:
        article = article_data
    slug = article["slug"]
    assert isinstance(slug, str) and slug, "Article slug is missing or empty"

    # 2. Create a comment on the article
    comment_url = f"{BASE_URL}/articles/{slug}/comments"
    comment_payload = {
        "comment": {
            "body": "This is my test comment"
        }
    }
    comment_resp = requests.post(
        comment_url,
        json=comment_payload,
        timeout=TIMEOUT,
        headers=headers
    )
    # Requirement explicitly expects status 200
    assert comment_resp.status_code == 200, f"Comment creation returned status {comment_resp.status_code}"
    comment_data = comment_resp.json()
    # The response contains an article with embedded comments
    assert "article" in comment_data, "Response missing 'article' key after comment creation"
    comments = comment_data["article"].get("comments", [])
    assert isinstance(comments, list), "Comments field is not a list"
    assert len(comments) >= 1, "Comments array length is less than 1 after comment creation"

    # 3. Retrieve comments for the article
    get_comments_resp = requests.get(
        comment_url,
        timeout=TIMEOUT,
        headers={"Content-Type": "application/json"}
    )
    assert get_comments_resp.status_code == 200, f"GET comments returned status {get_comments_resp.status_code}"
    get_comments_data = get_comments_resp.json()
    assert "comments" in get_comments_data, "GET comments response missing 'comments' key"
    retrieved_comments = get_comments_data["comments"]
    assert isinstance(retrieved_comments, list), "Retrieved comments is not a list"

    # Verify that the comment with the expected body exists
    matching_comments = [
        c for c in retrieved_comments
        if c.get("body") == "This is my test comment"
    ]
    assert matching_comments, "No comment with the expected body found in retrieved comments"

    # Verify that the comment has an 'id' field that is a number
    for c in matching_comments:
        assert "id" in c, "Comment missing 'id' field"
        assert isinstance(c["id"], int), f"Comment id is not an integer: {c['id']}"
        # Only need to check one; break after first
        break
    # End of test
    # Note: The test assumes a clean environment where the user does not already exist.
    # If the user exists, the test will attempt to log in instead of registering.
