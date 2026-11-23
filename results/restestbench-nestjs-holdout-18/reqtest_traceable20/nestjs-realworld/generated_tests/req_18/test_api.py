import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request


def test_taglist_handling():
    # 1. Create a new user
    user_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload, timeout=TIMEOUT)
    assert resp.status_code == 201, f"User creation failed: {resp.status_code} {resp.text}"
    user_data = resp.json()
    assert "user" in user_data, "User response missing 'user' key"
    token = user_data["user"].get("token")
    assert token, "Token missing in user response"

    auth_headers = {"Authorization": f"Token {token}"}

    # 2. Create an article with a non-empty tag list
    article_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "A test article with multiple tags",
            "body": "This is the body of the article.",
            "tagList": ["tag1", "tag2", "tag3"],
        }
    }
    resp = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    article_data = resp.json()
    slug = article_data.get("slug")
    assert slug, "Slug missing in article creation response"

    # 3. Retrieve the article and verify the tag list
    resp = requests.get(f"{BASE_URL}/articles/{slug}", timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get article failed: {resp.status_code} {resp.text}"
    article = resp.json().get("article")
    assert article is not None, "Article missing in get response"
    assert (
        article.get("tagList") == ["tag1", "tag2", "tag3"]
    ), f"Tag list mismatch: {article.get('tagList')}"

    # 4. Create another article with an empty tag list
    empty_tag_payload = {
        "article": {
            "title": "Empty Tag Article",
            "description": "A test article with no tags",
            "body": "This is the body of the article.",
            "tagList": [],
        }
    }
    resp = requests.post(
        f"{BASE_URL}/articles",
        json=empty_tag_payload,
        headers=auth_headers,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Article creation with empty tags failed: {resp.status_code} {resp.text}"
    empty_article_data = resp.json()
    empty_slug = empty_article_data.get("slug")
    assert empty_slug, "Slug missing in empty tag article creation response"

    # 5. Retrieve the empty-tag article and verify the tag list is empty
    resp = requests.get(f"{BASE_URL}/articles/{empty_slug}", timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get empty tag article failed: {resp.status_code} {resp.text}"
    empty_article = resp.json().get("article")
    assert empty_article is not None, "Article missing in get response for empty tag article"
    assert (
        empty_article.get("tagList") == []
    ), f"Tag list not empty: {empty_article.get('tagList')}"
