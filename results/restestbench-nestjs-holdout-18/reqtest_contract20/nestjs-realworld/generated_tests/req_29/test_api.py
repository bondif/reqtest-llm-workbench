import requests
import pytest

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

def test_user_deletion_blocked_by_article():
    # Create user1
    user_payload = {
        "user": {
            "username": "orphanauthor1",
            "email": "orphanauthor1@test.com",
            "password": "pass123"
        }
    }
    r = requests.post(f"{BASE_URL}/users", json=user_payload, timeout=TIMEOUT)
    assert r.status_code == 201, f"User creation failed: {r.status_code} {r.text}"
    token = r.json()["user"]["token"]
    auth_header = {"Authorization": f"Token {token}"}

    # Create article
    article_payload = {
        "article": {
            "title": "Orphan Article Test",
            "description": "test description",  # description is required but not detailed in spec
            "body": "test body"                # body is required but not detailed in spec
        }
    }
    r = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_header, timeout=TIMEOUT)
    assert r.status_code == 201, f"Article creation failed: {r.status_code} {r.text}"
    article_slug = r.json()["slug"]

    # GET /articles and verify article exists with author username 'orphanauthor1'
    r = requests.get(f"{BASE_URL}/articles", timeout=TIMEOUT)
    assert r.status_code == 200, f"GET /articles failed: {r.status_code} {r.text}"
    articles = r.json().get("articles", [])
    found = False
    for art in articles:
        if art.get("slug") == article_slug and art.get("author", {}).get("username") == "orphanauthor1":
            found = True
            break
    assert found, "Created article not found in article list"

    # DELETE /users/orphanauthor1@test.com and expect 500 (FK constraint error)
    r = requests.delete(f"{BASE_URL}/users/orphanauthor1@test.com", headers=auth_header, timeout=TIMEOUT)
    assert r.status_code == 500, f"Expected 500 on user deletion, got {r.status_code}"

    # GET /articles again and verify article still exists
    r = requests.get(f"{BASE_URL}/articles", timeout=TIMEOUT)
    assert r.status_code == 200, f"GET /articles after deletion failed: {r.status_code} {r.text}"
    articles = r.json().get("articles", [])
    found = False
    for art in articles:
        if art.get("slug") == article_slug:
            found = True
            break
    assert found, "Article missing after attempted user deletion"
