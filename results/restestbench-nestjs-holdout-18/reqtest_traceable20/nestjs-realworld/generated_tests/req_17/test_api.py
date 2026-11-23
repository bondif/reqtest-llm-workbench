import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(url, json=payload, timeout=TIMEOUT)
    # Registration should succeed with 201 Created
    assert resp.status_code == 201, f"User registration failed: {resp.status_code} {resp.text}"
    return resp.json()


def create_article(token: str, title: str, description: str, body: str) -> dict:
    """Create an article using the provided JWT token."""
    url = f"{BASE_URL}/articles"
    headers = {"Authorization": f"Token {token}"}
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
        }
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    # Article creation should succeed with 201 Created
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    return resp.json()


def get_articles_by_author(author: str) -> dict:
    """Retrieve articles filtered by author."""
    url = f"{BASE_URL}/articles"
    params = {"author": author}
    resp = requests.get(url, params=params, timeout=TIMEOUT)
    # GET /articles should succeed with 200 OK
    assert resp.status_code == 200, f"Get articles failed: {resp.status_code} {resp.text}"
    return resp.json()


@pytest.mark.timeout(TIMEOUT)
def test_author_article_relationship():
    # Create user1
    user1 = register_user(
        username="articleauthor1",
        email="articleauthor1@test.com",
        password="pass123",
    )
    token1 = user1["user"]["token"]

    # Create user2
    user2 = register_user(
        username="articleauthor2",
        email="articleauthor2@test.com",
        password="pass123",
    )
    token2 = user2["user"]["token"]

    # User1 creates an article
    article1 = create_article(
        token=token1,
        title="User1 Article",
        description="Description for User1's article",
        body="Body content for User1's article",
    )
    slug1 = article1["slug"]

    # User2 creates an article
    article2 = create_article(
        token=token2,
        title="User2 Article",
        description="Description for User2's article",
        body="Body content for User2's article",
    )
    slug2 = article2["slug"]

    # Verify that querying by author=articleauthor1 returns only User1's article
    result1 = get_articles_by_author("articleauthor1")
    assert result1["articlesCount"] == 1, (
        f"Expected 1 article for author 'articleauthor1', got {result1['articlesCount']}"
    )
    assert len(result1["articles"]) == 1, (
        f"Expected 1 article object in list for author 'articleauthor1', got {len(result1['articles'])}"
    )
    article_obj1 = result1["articles"][0]
    assert article_obj1["title"] == "User1 Article", (
        f"Article title mismatch for author 'articleauthor1': expected 'User1 Article', got '{article_obj1['title']}'"
    )
    assert article_obj1["author"]["username"] == "articleauthor1", (
        f"Article author mismatch for author 'articleauthor1': expected 'articleauthor1', got '{article_obj1['author']['username']}'"
    )
    # Ensure the slug matches the created article
    assert article_obj1["slug"] == slug1, (
        f"Article slug mismatch for author 'articleauthor1': expected '{slug1}', got '{article_obj1['slug']}'"
    )

    # Verify that querying by author=articleauthor2 returns only User2's article
    result2 = get_articles_by_author("articleauthor2")
    assert result2["articlesCount"] == 1, (
        f"Expected 1 article for author 'articleauthor2', got {result2['articlesCount']}"
    )
    assert len(result2["articles"]) == 1, (
        f"Expected 1 article object in list for author 'articleauthor2', got {len(result2['articles'])}"
    )
    article_obj2 = result2["articles"][0]
    assert article_obj2["title"] == "User2 Article", (
        f"Article title mismatch for author 'articleauthor2': expected 'User2 Article', got '{article_obj2['title']}'"
    )
    assert article_obj2["author"]["username"] == "articleauthor2", (
        f"Article author mismatch for author 'articleauthor2': expected 'articleauthor2', got '{article_obj2['author']['username']}'"
    )
    assert article_obj2["slug"] == slug2, (
        f"Article slug mismatch for author 'articleauthor2': expected '{slug2}', got '{article_obj2['slug']}'"
    )
    # End of test
    # Note: No cleanup is performed; the test assumes a fresh environment or that duplicate
    # user creation will not occur. If the environment is not fresh, registration may fail
    # with a 422 error, causing the test to fail. This behavior is intentional to detect
    # state persistence issues.
