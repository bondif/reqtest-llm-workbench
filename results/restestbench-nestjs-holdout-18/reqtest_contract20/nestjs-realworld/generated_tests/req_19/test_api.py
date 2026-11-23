import time
from datetime import datetime
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000"
LOGIN_URL = f"{BASE_URL}/users/login"
ARTICLES_URL = f"{BASE_URL}/articles"
ARTICLE_DETAIL_URL = f"{BASE_URL}/articles/{{slug}}"

TIMEOUT = 20  # seconds


def test_timestamp_update_hook():
    """
    Test that the @BeforeUpdate hook correctly updates the 'updated' timestamp
    while leaving the 'created' timestamp unchanged.
    """
    # 1. Login (or create) user
    login_payload = {
        "user": {
            "email": "timestampuser1@test.com",
            "password": "pass123",
        }
    }
    login_resp = requests.post(LOGIN_URL, json=login_payload, timeout=TIMEOUT)
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.status_code}"
    login_data = login_resp.json()
    assert "user" in login_data, "Login response missing 'user' key"
    token = login_data["user"]["token"]
    headers = {"Authorization": token}

    # 2. Create article
    create_payload = {
        "article": {
            "title": "Timestamp Test Article",
            "description": "Test description",  # description is required but format unspecified
            "body": "Test body",  # body is required but format unspecified
            "tagList": [],
        }
    }
    create_resp = requests.post(ARTICLES_URL, json=create_payload, headers=headers, timeout=TIMEOUT)
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.status_code}"
    create_data = create_resp.json()
    for key in ("slug", "created", "updated"):
        assert key in create_data, f"Missing '{key}' in article creation response"
    slug = create_data["slug"]
    created_original = datetime.fromisoformat(create_data["created"])
    updated_original = datetime.fromisoformat(create_data["updated"])

    # 3. Wait briefly to ensure timestamp difference
    time.sleep(1)

    # 4. Update article title
    update_payload = {
        "article": {
            "title": "Updated Timestamp Article",
            "description": "Test description",
            "body": "Test body",
        }
    }
    update_resp = requests.put(
        ARTICLE_DETAIL_URL.format(slug=slug),
        json=update_payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert update_resp.status_code == 200, f"Article update failed: {update_resp.status_code}"
    update_data = update_resp.json()
    assert "article" in update_data, "Update response missing 'article' key"

    # 5. Retrieve article
    get_resp = requests.get(
        ARTICLE_DETAIL_URL.format(slug=slug),
        headers=headers,
        timeout=TIMEOUT,
    )
    assert get_resp.status_code == 200, f"Article retrieval failed: {get_resp.status_code}"
    get_data = get_resp.json()
    assert "article" in get_data, "Get response missing 'article' key"
    article = get_data["article"]
    for key in ("created", "updated"):
        assert key in article, f"Missing '{key}' in article data"

    created_new = datetime.fromisoformat(article["created"])
    updated_new = datetime.fromisoformat(article["updated"])

    # 6. Assertions
    assert created_new == created_original, "Created timestamp changed after update"
    assert updated_new > updated_original, "Updated timestamp did not change to a newer value"
    assert updated_new != updated_original, "Updated timestamp unchanged after update"  # redundant but explicit

    # 7. Optional: verify title changed
    assert article["title"] == "Updated Timestamp Article", "Article title not updated correctly"
