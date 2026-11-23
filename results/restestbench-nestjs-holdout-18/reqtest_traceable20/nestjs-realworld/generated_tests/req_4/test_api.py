import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20

USERNAME = "updateuser1"
EMAIL = "updateuser1@test.com"
PASSWORD = "pass123"

ORIGINAL_TITLE = "Original Title"
ORIGINAL_DESCRIPTION = "Original description"
ORIGINAL_BODY = "Original body"

UPDATED_TITLE = "Updated Title"
UPDATED_DESCRIPTION = "Updated description"


def create_user():
    """Create a new user. If the user already exists, log in instead."""
    payload = {
        "user": {
            "username": USERNAME,
            "email": EMAIL,
            "password": PASSWORD,
        }
    }
    resp = requests.post(
        f"{BASE_URL}/users",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    if resp.status_code == 201:
        token = resp.json()["user"]["token"]
        return token
    elif resp.status_code == 422:
        # User already exists; attempt to log in
        login_payload = {
            "user": {
                "email": EMAIL,
                "password": PASSWORD,
            }
        }
        login_resp = requests.post(
            f"{BASE_URL}/users/login",
            json=login_payload,
            headers={"Content-Type": "application/json"},
            timeout=TIMEOUT,
        )
        assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.status_code}"
        return login_resp.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected status code when creating user: {resp.status_code}")


def create_article(token):
    """Create an article and return its slug."""
    payload = {
        "article": {
            "title": ORIGINAL_TITLE,
            "description": ORIGINAL_DESCRIPTION,
            "body": ORIGINAL_BODY,
        }
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {token}",
    }
    resp = requests.post(
        f"{BASE_URL}/articles",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code}"
    slug = resp.json()["article"]["slug"]
    return slug


def update_article(token, slug):
    """Update the article's title and description."""
    payload = {
        "article": {
            "title": UPDATED_TITLE,
            "description": UPDATED_DESCRIPTION,
        }
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {token}",
    }
    resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        json=payload,
        headers=headers,
        timeout=TIMEOUT,
    )
    return resp


def get_article(slug):
    """Retrieve an article by slug."""
    resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT,
    )
    return resp


@pytest.mark.timeout(TIMEOUT)
def test_update_article():
    # Create or log in user
    token = create_user()

    # Create article
    slug = create_article(token)

    # Update article
    update_resp = update_article(token, slug)
    assert update_resp.status_code == 200, f"Update failed with status {update_resp.status_code}"
    updated_article = update_resp.json()["article"]

    # Verify updated fields
    assert updated_article["title"] == UPDATED_TITLE, "Title was not updated correctly"
    assert updated_article["description"] == UPDATED_DESCRIPTION, "Description was not updated correctly"
    # Verify slug unchanged
    assert updated_article["slug"] == slug, "Slug changed after update"

    # Retrieve article by original slug
    get_resp = get_article(slug)
    assert get_resp.status_code == 200, f"Get article failed with status {get_resp.status_code}"
    retrieved_article = get_resp.json()["article"]

    # Verify retrieved article has updated values
    assert retrieved_article["title"] == UPDATED_TITLE, "Retrieved title does not match updated title"
    assert retrieved_article["description"] == UPDATED_DESCRIPTION, "Retrieved description does not match updated description"
    # Verify slug remains the same
    assert retrieved_article["slug"] == slug, "Retrieved slug does not match original slug"

    # Note: The slug format is implementation dependent; we only check that it remains unchanged.
