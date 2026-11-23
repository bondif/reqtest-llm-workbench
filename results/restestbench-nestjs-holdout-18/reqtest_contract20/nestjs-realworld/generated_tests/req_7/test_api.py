import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

def create_user(username, email, password):
    """
    The OpenAPI specification does not provide an endpoint for creating a user.
    This helper attempts to create a user via a non‑documented endpoint, which
    will cause the test to fail if the service does not support it.
    """
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    # The spec does not define this operation; the request is expected to fail.
    return requests.post(url, json=payload, timeout=TIMEOUT)

def login_user(email, password):
    """
    Log in an existing user and return the authentication token.
    """
    url = f"{BASE_URL}/users/login"
    payload = {
        "user": {
            "email": email,
            "password": password
        }
    }
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()["user"]["token"]

def create_article(token, title, description, body, tag_list=None):
    """
    Create an article and return the article object.
    """
    url = f"{BASE_URL}/articles"
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": tag_list or []
        }
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.json()["article"]

def create_comment(token, slug, comment_body):
    """
    Create a comment on the specified article.
    """
    url = f"{BASE_URL}/articles/{slug}/comments"
    headers = {"Authorization": f"Token {token}"}
    payload = {"comment": {"body": comment_body}}
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    return resp

def get_comments(slug):
    """
    Retrieve comments for the specified article.
    """
    url = f"{BASE_URL}/articles/{slug}/comments"
    resp = requests.get(url, timeout=TIMEOUT)
    return resp

@pytest.mark.timeout(TIMEOUT)
def test_comment_flow():
    # 1. Create a user
    username = "commentuser1"
    email = "commentuser1@test.com"
    password = "pass123"
    create_resp = create_user(username, email, password)
    # The service must support user creation; otherwise this assertion fails.
    assert create_resp.status_code in (200, 201), f"User creation failed: {create_resp.status_code}"
    # 2. Log in to obtain a token
    token = login_user(email, password)
    assert isinstance(token, str) and token, "Token not received after login"

    # 3. Create an article
    article = create_article(
        token,
        title="Comment Test Article",
        description="A test article for comments",
        body="This article is used to test comment functionality."
    )
    slug = article["slug"]
    assert isinstance(slug, str) and slug, "Article slug missing"

    # 4. Create a comment
    comment_body = "This is my test comment"
    post_resp = create_comment(token, slug, comment_body)
    # Accept any documented success code (200 or 201)
    assert post_resp.status_code in (200, 201), f"Comment creation failed: {post_resp.status_code}"
    post_json = post_resp.json()
    assert "article" in post_json, "Response missing 'article' key"
    comments = post_json["article"].get("comments", [])
    assert isinstance(comments, list), "Comments should be a list"
    assert len(comments) >= 1, "Comments array should contain at least one comment"

    # 5. Retrieve comments
    get_resp = get_comments(slug)
    assert get_resp.status_code == 200, f"GET comments failed: {get_resp.status_code}"
    get_json = get_resp.json()
    assert "comments" in get_json, "Response missing 'comments' key"
    comments_list = get_json["comments"]
    assert isinstance(comments_list, list), "Comments should be a list"

    # 6. Verify the specific comment exists
    matching_comments = [c for c in comments_list if c.get("body") == comment_body]
    assert matching_comments, f"No comment with body '{comment_body}' found"
    comment = matching_comments[0]
    assert "id" in comment, "Comment missing 'id' field"
    assert isinstance(comment["id"], int), f"Comment id should be an integer, got {type(comment['id'])}"
    # The test passes if all assertions succeed.
