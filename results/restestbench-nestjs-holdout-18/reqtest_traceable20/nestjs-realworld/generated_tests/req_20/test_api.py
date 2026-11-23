import json
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds


def create_user(username: str, email: str, password: str) -> str:
    """
    Register a new user and return the authentication token.
    """
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    response = requests.post(url, json=payload, timeout=TIMEOUT)
    # Expected behavior: 201 Created with a token in the response
    assert response.status_code == 201, f"User creation failed: {response.status_code} {response.text}"
    data = response.json()
    assert "user" in data, "Response missing 'user' key"
    assert "token" in data["user"], "Response missing 'token' key"
    return data["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> str:
    """
    Create an article and return its slug.
    """
    url = f"{BASE_URL}/articles"
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json",
    }
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    response = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    # Expected behavior: 201 Created with a slug in the response
    assert response.status_code == 201, f"Article creation failed: {response.status_code} {response.text}"
    data = response.json()
    assert "slug" in data, "Response missing 'slug' key"
    return data["slug"]


@pytest.mark.timeout(TIMEOUT)
def test_duplicate_title_slug_generation():
    """
    Test that creating two articles with the same title generates distinct slugs.
    """
    # Create user1
    username = "sluguser1"
    email = "sluguser1@test.com"
    password = "pass123"
    token = create_user(username, email, password)

    # Article details
    title = "Duplicate Title Article"
    description = "Test description"
    body = "Test body"

    # Create first article
    slug1 = create_article(token, title, description, body)
    # Verify slug format
    assert slug1.startswith("duplicate-title-article-"), (
        f"Slug '{slug1}' does not start with expected prefix"
    )

    # Create second article with the same title
    slug2 = create_article(token, title, description, body)
    # Verify slug format
    assert slug2.startswith("duplicate-title-article-"), (
        f"Slug '{slug2}' does not start with expected prefix"
    )

    # Verify that the two slugs are distinct
    assert slug1 != slug2, f"Slugs should be different but both are '{slug1}'"

    # Optional: ensure slugs are non-empty strings
    assert isinstance(slug1, str) and slug1, "First slug is empty or not a string"
    assert isinstance(slug2, str) and slug2, "Second slug is empty or not a string"
    # End of test
    # Note: If the service incorrectly generates identical slugs, the test will fail at the assertion above.
