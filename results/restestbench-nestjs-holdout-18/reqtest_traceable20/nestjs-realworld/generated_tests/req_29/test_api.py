import requests
import pytest

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request

def test_user_article_deletion_fk():
    """
    Test that deleting a user fails with a 500 FK constraint error and that
    the user's article remains in the system.
    """
    # 1. Create user1
    user_payload = {
        "user": {
            "username": "orphanauthor1",
            "email": "orphanauthor1@test.com",
            "password": "pass123"
        }
    }
    r = requests.post(f"{BASE_URL}/users", json=user_payload, timeout=TIMEOUT)
    assert r.status_code == 201, f"User creation failed: {r.status_code}"
    user_data = r.json()
    token = user_data["user"]["token"]
    auth_header = {"Authorization": f"Token {token}"}

    # 2. User1 creates an article
    article_payload = {
        "article": {
            "title": "Orphan Article Test",
            "description": "Test article description",
            "body": "Test article body",
            "tagList": []
        }
    }
    r = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_header, timeout=TIMEOUT)
    assert r.status_code == 201, f"Article creation failed: {r.status_code}"
    article_data = r.json()
    article_slug = article_data["slug"]

    # 3. GET /api/articles and verify article exists with author username 'orphanauthor1'
    r = requests.get(f"{BASE_URL}/articles", params={"author": "orphanauthor1"}, timeout=TIMEOUT)
    assert r.status_code == 200, f"Fetching articles failed: {r.status_code}"
    articles = r.json()["articles"]
    found = any(
        a["slug"] == article_slug and a["author"]["username"] == "orphanauthor1"
        for a in articles
    )
    assert found, "Article not found after creation"

    # 4. DELETE /api/users/orphanauthor1@test.com and verify response is 500
    # Note: The OpenAPI spec does not define this endpoint; the test expects a 500 FK error.
    r = requests.delete(f"{BASE_URL}/users/orphanauthor1@test.com", timeout=TIMEOUT)
    assert r.status_code == 500, f"Expected 500 FK error, got {r.status_code}"

    # 5. GET /api/articles again and verify article still exists
    r = requests.get(f"{BASE_URL}/articles", params={"author": "orphanauthor1"}, timeout=TIMEOUT)
    assert r.status_code == 200, f"Fetching articles after deletion attempt failed: {r.status_code}"
    articles = r.json()["articles"]
    found = any(
        a["slug"] == article_slug and a["author"]["username"] == "orphanauthor1"
        for a in articles
    )
    assert found, "Article missing after failed user deletion"
