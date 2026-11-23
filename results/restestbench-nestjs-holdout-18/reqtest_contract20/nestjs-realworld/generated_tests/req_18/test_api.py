import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds

def test_tag_list_handling():
    # Create a user
    user_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user_payload, timeout=TIMEOUT)
    assert resp.status_code in (200, 201), f"User creation failed: {resp.status_code} {resp.text}"
    token = resp.json()["user"]["token"]

    # Login to obtain a fresh token (in case the create endpoint does not return one)
    login_payload = {
        "user": {
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=login_payload, timeout=TIMEOUT)
    assert resp.status_code in (200, 201), f"Login failed: {resp.status_code} {resp.text}"
    token = resp.json()["user"]["token"]
    auth_headers = {"Authorization": token}

    # Create first article with tags
    article_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "An article with multiple tags",
            "body": "Content of the article.",
            "tagList": ["tag1", "tag2", "tag3"]
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    slug1 = resp.json()["slug"]
    assert isinstance(slug1, str) and slug1, "Slug should be a non-empty string"

    # Retrieve the article and verify tagList
    resp = requests.get(f"{BASE_URL}/articles/{slug1}", timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get article failed: {resp.status_code} {resp.text}"
    article_data = resp.json()["article"]
    tag_list1 = article_data["tagList"]
    assert isinstance(tag_list1, list), "tagList should be a list"
    assert tag_list1 == ["tag1", "tag2", "tag3"], f"Expected tags ['tag1', 'tag2', 'tag3'], got {tag_list1}"
    assert all(isinstance(tag, str) for tag in tag_list1), "All tags should be strings"
    assert len(tag_list1) == 3, f"Expected 3 tags, got {len(tag_list1)}"
    assert article_data["title"] == "Multi Tag Article", "Article title mismatch"
    assert article_data["slug"] == slug1, "Slug mismatch"

    # Create second article with empty tagList
    article_payload_empty = {
        "article": {
            "title": "Multi Tag Article",
            "description": "An article with no tags",
            "body": "Content of the article.",
            "tagList": []
        }
    }
    resp = requests.post(f"{BASE_URL}/articles", json=article_payload_empty, headers=auth_headers, timeout=TIMEOUT)
    assert resp.status_code == 201, f"Article creation with empty tags failed: {resp.status_code} {resp.text}"
    slug2 = resp.json()["slug"]
    assert isinstance(slug2, str) and slug2, "Slug should be a non-empty string"

    # Retrieve the second article and verify tagList is empty
    resp = requests.get(f"{BASE_URL}/articles/{slug2}", timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get article failed: {resp.status_code} {resp.text}"
    article_data2 = resp.json()["article"]
    tag_list2 = article_data2["tagList"]
    assert isinstance(tag_list2, list), "tagList should be a list"
    assert tag_list2 == [], f"Expected empty tagList, got {tag_list2}"
    assert len(tag_list2) == 0, f"Expected 0 tags, got {len(tag_list2)}"
    assert article_data2["title"] == "Multi Tag Article", "Article title mismatch for second article"
    assert article_data2["slug"] == slug2, "Slug mismatch for second article"
