import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds


def register_user(username: str, email: str, password: str) -> str:
    """Register a new user and return the authentication token."""
    url = f"{BASE_URL}/users"
    payload = {"user": {"username": username, "email": email, "password": password}}
    headers = {"Content-Type": "application/json"}
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code in (200, 201), f"User registration failed: {resp.status_code}"
    data = resp.json()
    assert "user" in data, "Response missing 'user' key"
    assert "token" in data["user"], "User response missing token"
    return data["user"]["token"]


def create_article(token: str, title: str, description: str, body: str) -> str:
    """Create an article and return its slug."""
    url = f"{BASE_URL}/articles"
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body,
            "tagList": [],
        }
    }
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {token}",
    }
    resp = requests.post(url, json=payload, headers=headers, timeout=TIMEOUT)
    assert resp.status_code in (200, 201), f"Article creation failed: {resp.status_code}"
    data = resp.json()
    assert "article" in data, "Response missing 'article' key"
    assert "slug" in data["article"], "Article response missing slug"
    return data["article"]["slug"]


def follow_user(token: str, username_to_follow: str) -> None:
    """Follow a user."""
    url = f"{BASE_URL}/profiles/{username_to_follow}/follow"
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(url, headers=headers, timeout=TIMEOUT)
    assert resp.status_code in (200, 201), f"Follow user failed: {resp.status_code}"
    data = resp.json()
    assert "profile" in data, "Response missing 'profile' key"
    # The 'following' field should be True after following
    assert data["profile"]["following"] is True, "Profile following flag not set to True"


def get_feed(token: str) -> dict:
    """Retrieve the authenticated user's article feed."""
    url = f"{BASE_URL}/articles/feed"
    headers = {"Authorization": f"Token {token}"}
    resp = requests.get(url, headers=headers, timeout=TIMEOUT)
    assert resp.status_code == 200, f"Get feed failed: {resp.status_code}"
    data = resp.json()
    assert "articlesCount" in data, "Feed response missing 'articlesCount'"
    assert "articles" in data, "Feed response missing 'articles'"
    return data


@pytest.mark.timeout(TIMEOUT)
def test_feed_following_behavior():
    # Register three users
    token_user1 = register_user("feeduser1", "feeduser1@test.com", "pass123")
    token_user2 = register_user("feedauthor1", "feedauthor1@test.com", "pass123")
    token_user3 = register_user("feedauthor2", "feedauthor2@test.com", "pass123")

    # User2 creates an article that should appear in the feed after following
    title_followed = "Article By Followed"
    slug_followed = create_article(
        token_user2,
        title=title_followed,
        description="Desc for followed article",
        body="Body content for followed article",
    )

    # User3 creates an article that should NOT appear in the feed
    title_not_followed = "Article By Not Followed"
    slug_not_followed = create_article(
        token_user3,
        title=title_not_followed,
        description="Desc for not followed article",
        body="Body content for not followed article",
    )

    # User1 checks feed before following anyone
    feed_before = get_feed(token_user1)
    assert feed_before["articlesCount"] == 0, (
        f"Expected 0 articles before following, got {feed_before['articlesCount']}"
    )
    assert feed_before["articles"] == [], "Expected empty articles list before following"

    # User1 follows user2
    follow_user(token_user1, "feedauthor1")

    # User1 checks feed after following user2
    feed_after = get_feed(token_user1)
    assert feed_after["articlesCount"] == 1, (
        f"Expected 1 article after following, got {feed_after['articlesCount']}"
    )
    assert len(feed_after["articles"]) == 1, "Expected exactly one article in feed"

    # Extract the article title from the feed
    article_titles = [article["title"] for article in feed_after["articles"]]
    assert title_followed in article_titles, (
        f"Feed missing expected article '{title_followed}'"
    )
    assert title_not_followed not in article_titles, (
        f"Feed incorrectly contains article '{title_not_followed}'"
    )
    # Optional: verify that the slug matches the created article
    feed_slugs = [article["slug"] for article in feed_after["articles"]]
    assert slug_followed in feed_slugs, "Feed article slug does not match created article"

    # The test passes if all assertions succeed. Any deviation indicates a defect.
