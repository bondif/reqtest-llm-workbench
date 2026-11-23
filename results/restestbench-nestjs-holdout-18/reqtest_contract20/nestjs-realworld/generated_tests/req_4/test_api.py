import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds

def test_update_article_flow():
    """
    Test creating a user, creating an article, updating it, and verifying the changes.
    """
    # ------------------------------------------------------------------
    # Create a new user.  The OpenAPI spec provided does not declare a
    # user creation endpoint, but the real service is expected to support
    # POST /users for registration.  This request is included for
    # completeness; if the endpoint is not present the test will fail,
    # indicating a missing feature in the service.
    # ------------------------------------------------------------------
    user_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    create_user_resp = requests.post(
        f"{BASE_URL}/users",
        json=user_payload,
        timeout=TIMEOUT
    )
    # Accept 201 Created or 200 OK if the user already exists
    assert create_user_resp.status_code in (200, 201), (
        f"User creation failed: {create_user_resp.status_code} {create_user_resp.text}"
    )

    # ------------------------------------------------------------------
    # Log in to obtain an authentication token.
    # ------------------------------------------------------------------
    login_payload = {
        "user": {
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=TIMEOUT
    )
    assert login_resp.status_code in (200, 201), (
        f"Login failed: {login_resp.status_code} {login_resp.text}"
    )
    token = login_resp.json()["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # ------------------------------------------------------------------
    # Create an article.
    # ------------------------------------------------------------------
    article_payload = {
        "article": {
            "title": "Original Title",
            "description": "Original description",
            "body": "Original body"
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert create_article_resp.status_code == 201, (
        f"Article creation failed: {create_article_resp.status_code} {create_article_resp.text}"
    )
    article_data = create_article_resp.json()
    # The spec for POST /articles returns the article directly, not wrapped.
    # Extract the slug for later use.
    slug = article_data["slug"]

    # ------------------------------------------------------------------
    # Update the article.
    # ------------------------------------------------------------------
    update_payload = {
        "article": {
            "title": "Updated Title",
            "description": "Updated description"
        }
    }
    update_resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        json=update_payload,
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert update_resp.status_code == 200, (
        f"Article update failed: {update_resp.status_code} {update_resp.text}"
    )
    updated_article = update_resp.json()["article"]
    # Verify updated fields
    assert updated_article["title"] == "Updated Title", (
        f"Title not updated: expected 'Updated Title', got '{updated_article['title']}'"
    )
    assert updated_article["description"] == "Updated description", (
        f"Description not updated: expected 'Updated description', got '{updated_article['description']}'"
    )
    # Verify slug unchanged
    assert updated_article["slug"] == slug, (
        f"Slug changed: expected '{slug}', got '{updated_article['slug']}'"
    )

    # ------------------------------------------------------------------
    # Retrieve the article by the original slug and verify the updates.
    # ------------------------------------------------------------------
    get_resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, (
        f"Article retrieval failed: {get_resp.status_code} {get_resp.text}"
    )
    retrieved_article = get_resp.json()["article"]
    assert retrieved_article["title"] == "Updated Title", (
        f"Retrieved title mismatch: expected 'Updated Title', got '{retrieved_article['title']}'"
    )
    assert retrieved_article["description"] == "Updated description", (
        f"Retrieved description mismatch: expected 'Updated description', got '{retrieved_article['description']}'"
    )
    # The slug should remain the same
    assert retrieved_article["slug"] == slug, (
        f"Retrieved slug mismatch: expected '{slug}', got '{retrieved_article['slug']}'"
    )
