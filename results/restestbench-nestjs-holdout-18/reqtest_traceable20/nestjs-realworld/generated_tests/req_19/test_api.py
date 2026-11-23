import json
import time
from datetime import datetime
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request

def parse_iso_datetime(dt_str: str) -> datetime:
    """
    Parse an ISO 8601 datetime string, handling the trailing 'Z' for UTC.
    """
    if dt_str.endswith("Z"):
        dt_str = dt_str.replace("Z", "+00:00")
    return datetime.fromisoformat(dt_str)

@pytest.mark.timeout(120)  # overall test timeout
def test_timestamp_update_hook():
    # 1. Create a new user
    user_payload = {
        "user": {
            "username": "timestampuser1",
            "email": "timestampuser1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(
        f"{BASE_URL}/users",
        headers={"Content-Type": "application/json"},
        data=json.dumps(user_payload),
        timeout=TIMEOUT
    )
    assert resp.status_code == 201, f"Expected 201 Created, got {resp.status_code}"
    user_data = resp.json()
    assert "user" in user_data, "Response missing 'user' key"
    token = user_data["user"].get("token")
    assert token, "User token not returned"

    # 2. Create an article
    article_payload = {
        "article": {
            "title": "Timestamp Test Article",
            "description": "Testing timestamp update hook",
            "body": "This is a test article body."
        }
    }
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Token {token}"
        },
        data=json.dumps(article_payload),
        timeout=TIMEOUT
    )
    assert resp.status_code == 201, f"Expected 201 Created for article, got {resp.status_code}"
    article_data = resp.json()
    assert "article" in article_data, "Article response missing 'article' key"
    article = article_data["article"]
    slug = article.get("slug")
    created_str = article.get("created")
    updated_str = article.get("updated")
    assert slug, "Article slug not returned"
    assert created_str, "Article created timestamp not returned"
    assert updated_str, "Article updated timestamp not returned"

    original_created = parse_iso_datetime(created_str)
    original_updated = parse_iso_datetime(updated_str)

    # 3. Wait briefly to ensure timestamp difference
    time.sleep(1)

    # 4. Update the article title
    update_payload = {
        "article": {
            "title": "Updated Timestamp Article"
        }
    }
    resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Token {token}"
        },
        data=json.dumps(update_payload),
        timeout=TIMEOUT
    )
    assert resp.status_code == 200, f"Expected 200 OK for update, got {resp.status_code}"
    updated_article_data = resp.json()
    assert "article" in updated_article_data, "Update response missing 'article' key"
    updated_article = updated_article_data["article"]
    assert updated_article.get("title") == "Updated Timestamp Article", "Title not updated"

    # 5. Retrieve the article again
    resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT
    )
    assert resp.status_code == 200, f"Expected 200 OK for get, got {resp.status_code}"
    fetched_article_data = resp.json()
    assert "article" in fetched_article_data, "Get response missing 'article' key"
    fetched_article = fetched_article_data["article"]

    # Assertions for timestamp behavior
    fetched_created_str = fetched_article.get("created")
    fetched_updated_str = fetched_article.get("updated")
    assert fetched_created_str, "Fetched article missing created timestamp"
    assert fetched_updated_str, "Fetched article missing updated timestamp"

    fetched_created = parse_iso_datetime(fetched_created_str)
    fetched_updated = parse_iso_datetime(fetched_updated_str)

    # Created timestamp should remain unchanged
    assert fetched_created == original_created, (
        f"Created timestamp changed: original {original_created}, fetched {fetched_created}"
    )

    # Updated timestamp should be newer
    assert fetched_updated > original_updated, (
        f"Updated timestamp not newer: original {original_updated}, fetched {fetched_updated}"
    )

    # Additional assertions to confirm article integrity
    assert fetched_article.get("slug") == slug, "Slug changed after update"
    assert fetched_article.get("title") == "Updated Timestamp Article", "Title not updated in fetched article"
    # Author username should match the created user
    author = fetched_article.get("author", {})
    assert author.get("username") == "timestampuser1", "Author username mismatch"

    # Ensure the article's description and body remain unchanged (not required but useful)
    assert fetched_article.get("description") == article_payload["article"]["description"], (
        "Description changed unexpectedly"
    )
    assert fetched_article.get("body") == article_payload["article"]["body"], (
        "Body changed unexpectedly"
    )
    # Ensure the article's tag list remains unchanged (empty in this case)
    assert fetched_article.get("tagList") == article_payload["article"].get("tagList", []), (
        "Tag list changed unexpectedly"
    )
    # Ensure favoriteCount remains zero
    assert fetched_article.get("favoriteCount") == 0, "Favorite count changed unexpectedly"

    # The test passes if all assertions above succeed, confirming the @BeforeUpdate hook updates the 'updated' timestamp.
