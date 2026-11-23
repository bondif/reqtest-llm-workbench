import json
import re
import requests
import pytest

BASE_URL = "http://127.0.0.1:3000"
TIMEOUT = 20  # seconds

def register_user(username: str, email: str, password: str) -> str:
    """
    Register a new user. If the user already exists, the request will fail with 409.
    The function returns the authentication token on success.
    """
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    if resp.status_code == 201:
        return resp.json()["user"]["token"]
    # If the user already exists, try to log in instead
    if resp.status_code == 409:
        return login_user(email, password)
    resp.raise_for_status()

def login_user(email: str, password: str) -> str:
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

def create_article(token: str, title: str, description: str, body: str, tag_list=None) -> str:
    """
    Create an article and return its slug.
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
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    return resp.json()["slug"]

@pytest.mark.timeout(TIMEOUT)
def test_duplicate_title_slug_generation():
    """
    Test that creating two articles with the same title generates distinct slugs.
    """
    username = "sluguser1"
    email = "sluguser1@test.com"
    password = "pass123"

    # Register or log in the user
    token = register_user(username, email, password)

    title = "Duplicate Title Article"
    description = "A test article with duplicate title."
    body = "Lorem ipsum dolor sit amet."

    # Create first article
    slug1 = create_article(token, title, description, body)

    # Create second article with the same title
    slug2 = create_article(token, title, description, body)

    # Verify both slugs are returned
    assert slug1, "First article slug is empty"
    assert slug2, "Second article slug is empty"

    # Verify slugs start with the expected prefix
    prefix = "duplicate-title-article-"
    assert slug1.startswith(prefix), f"Slug '{slug1}' does not start with '{prefix}'"
    assert slug2.startswith(prefix), f"Slug '{slug2}' does not start with '{prefix}'"

    # Verify slugs are different
    assert slug1 != slug2, f"Slugs should be unique but both are '{slug1}'"

    # Optional: Verify that the suffixes are different (e.g., random UUID or hash)
    suffix1 = slug1[len(prefix):]
    suffix2 = slug2[len(prefix):]
    assert suffix1 != suffix2, "Slug suffixes should differ"

    # Ensure the slugs match the expected pattern (alphanumeric and hyphens)
    pattern = re.compile(r"^duplicate-title-article-[a-z0-9-]+$")
    assert pattern.match(slug1), f"Slug '{slug1}' does not match expected pattern"
    assert pattern.match(slug2), f"Slug '{slug2}' does not match expected pattern"
