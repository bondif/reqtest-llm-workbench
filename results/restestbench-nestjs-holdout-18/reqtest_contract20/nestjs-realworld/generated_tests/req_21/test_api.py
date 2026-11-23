import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
LOGIN_URL = f"{BASE_URL}/users/login"
CREATE_ARTICLE_URL = f"{BASE_URL}/articles"
GET_ARTICLE_URL = f"{BASE_URL}/articles/{{slug}}"

TIMEOUT = 20  # seconds


def test_article_title_and_description_persistence():
    """
    Test that an article created by a user retains its title and description when retrieved.
    """
    # --- Login as user1 ----------------------------------------------------
    # Note: The OpenAPI spec does not provide a user creation endpoint.
    # We assume that the user 'fieldsuser1' already exists in the system.
    login_payload = {
        "user": {
            "email": "fieldsuser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(LOGIN_URL, json=login_payload, timeout=TIMEOUT)
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_data = login_resp.json()
    assert "user" in login_data, "Login response missing 'user' key"
    assert "token" in login_data["user"], "Login response missing 'token' key"
    token = login_data["user"]["token"]
    auth_headers = {"Authorization": token}

    # --- Create article ----------------------------------------------------
    article_payload = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "Test article body content"
        }
    }
    create_resp = requests.post(
        CREATE_ARTICLE_URL,
        json=article_payload,
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.status_code} {create_resp.text}"
    create_data = create_resp.json()
    assert "slug" in create_data, "Create response missing 'slug'"
    slug = create_data["slug"]

    # --- Retrieve article --------------------------------------------------
    get_resp = requests.get(
        GET_ARTICLE_URL.format(slug=slug),
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, f"Get article failed: {get_resp.status_code} {get_resp.text}"
    get_data = get_resp.json()
    assert "article" in get_data, "Get response missing 'article' key"
    article = get_data["article"]

    # --- Assertions for title and description -----------------------------
    assert article.get("title") == "Test Article Title", (
        f"Title mismatch: expected 'Test Article Title', got {article.get('title')}"
    )
    assert article.get("description") == "Test article description content", (
        f"Description mismatch: expected 'Test article description content', got {article.get('description')}"
    )
