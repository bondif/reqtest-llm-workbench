import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds


def create_user():
    """Create a new user and return the authentication token."""
    username = f"user-{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "password123"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(
        f"{BASE_URL}/users",
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=TIMEOUT,
    )
    assert resp.status_code in (200, 201), f"User creation failed: {resp.status_code}"
    data = resp.json()
    token = data["user"]["token"]
    return token


def create_article(token, title, description, body):
    """Create an article with the given title."""
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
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
    return resp.json()["article"]["slug"]


def get_articles(params):
    """Retrieve articles with given query parameters."""
    resp = requests.get(
        f"{BASE_URL}/articles",
        params=params,
        timeout=TIMEOUT,
    )
    assert resp.status_code == 200, f"GET articles failed: {resp.status_code}"
    return resp.json()


@pytest.mark.timeout(TIMEOUT)
def test_article_pagination():
    """
    Test that pagination works correctly for the /api/articles endpoint.
    """
    # Create a user and obtain a token
    token = create_user()

    # Create 5 articles in order
    titles = [f"Article {i}" for i in range(1, 6)]
    slugs = []
    for title in titles:
        slug = create_article(
            token,
            title=title,
            description=f"Description for {title}",
            body=f"Body content for {title}",
        )
        slugs.append(slug)

    # GET /api/articles?limit=2
    first_page = get_articles({"limit": 2})
    # Verify articlesCount is 5 (total) but only 2 items returned
    assert "articlesCount" in first_page, "Missing articlesCount in response"
    assert first_page["articlesCount"] == 5, f"Expected articlesCount 5, got {first_page['articlesCount']}"
    assert len(first_page["articles"]) == 2, f"Expected 2 articles, got {len(first_page['articles'])}"
    first_slugs = [article["slug"] for article in first_page["articles"]]

    # GET /api/articles?limit=2&offset=2
    second_page = get_articles({"limit": 2, "offset": 2})
    assert len(second_page["articles"]) == 2, f"Expected 2 articles, got {len(second_page['articles'])}"
    second_slugs = [article["slug"] for article in second_page["articles"]]
    # Ensure the second page contains different articles than the first page
    assert set(second_slugs) != set(first_slugs), "Offset did not skip the first two articles"

    # GET /api/articles?limit=10
    all_page = get_articles({"limit": 10})
    # Verify that all 5 articles are returned
    assert len(all_page["articles"]) == 5, f"Expected 5 articles, got {len(all_page['articles'])}"
    all_slugs = [article["slug"] for article in all_page["articles"]]
    # Ensure that the set of slugs matches the created ones
    assert set(all_slugs) == set(slugs), "Returned articles do not match created articles"

    # Note: This test assumes a clean test environment where no other articles exist.
    # If the environment contains pre-existing articles, the articlesCount and pagination
    # assertions may fail. In such a case, the test should be run in isolation.
