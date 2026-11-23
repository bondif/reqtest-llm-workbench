import pytest
import requests
import json

BASE_URL = "http://127.0.0.1:3000"

# Helper to create a user and return the token
def create_user(username, email, password):
    url = f"{BASE_URL}/users"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    resp = requests.post(url, json=payload, timeout=20)
    assert resp.status_code == 201, f"User creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # The spec guarantees a 'user' object with a 'token' field
    token = data["user"]["token"]
    return token

# Helper to create an article and return its slug
def create_article(token, title, description, body):
    url = f"{BASE_URL}/articles"
    payload = {
        "article": {
            "title": title,
            "description": description,
            "body": body
        }
    }
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(url, json=payload, headers=headers, timeout=20)
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # The spec guarantees a 'slug' field in the returned article object
    slug = data["slug"]
    return slug

# Helper to follow a user
def follow_user(token, username_to_follow):
    url = f"{BASE_URL}/profiles/{username_to_follow}/follow"
    headers = {"Authorization": f"Token {token}"}
    resp = requests.post(url, headers=headers, timeout=20)
    # The spec does not declare this endpoint, but the test requirement expects it.
    # We accept any 2xx success code.
    assert resp.status_code // 100 == 2, f"Follow failed: {resp.status_code} {resp.text}"
    return resp

# Helper to get the feed
def get_feed(token, offset=None, limit=None):
    url = f"{BASE_URL}/articles/feed"
    headers = {"Authorization": f"Token {token}"}
    params = {}
    if offset is not None:
        params["offset"] = offset
    if limit is not None:
        params["limit"] = limit
    resp = requests.get(url, headers=headers, params=params, timeout=20)
    assert resp.status_code == 200, f"Feed retrieval failed: {resp.status_code} {resp.text}"
    return resp.json()

@pytest.mark.timeout(120)
def test_user_feed_follow_behavior():
    # Create three users
    token_user1 = create_user("feeduser1", "feeduser1@test.com", "pass123")
    token_user2 = create_user("feedauthor1", "feedauthor1@test.com", "pass123")
    token_user3 = create_user("feedauthor2", "feedauthor2@test.com", "pass123")

    # User2 creates an article
    slug_followed = create_article(token_user2, "Article By Followed", "desc", "body")

    # User3 creates an article
    slug_not_followed = create_article(token_user3, "Article By Not Followed", "desc", "body")

    # User1 checks feed before following anyone
    feed_before = get_feed(token_user1)
    assert feed_before["articlesCount"] == 0, f"Expected 0 articles before following, got {feed_before['articlesCount']}"
    assert len(feed_before["articles"]) == 0, f"Expected empty articles list before following, got {len(feed_before['articles'])}"

    # User1 follows user2
    follow_resp = follow_user(token_user1, "feedauthor1")
    # No further assertions on response body as spec does not define it

    # User1 checks feed after following user2
    feed_after = get_feed(token_user1)
    assert feed_after["articlesCount"] == 1, f"Expected 1 article after following, got {feed_after['articlesCount']}"
    assert len(feed_after["articles"]) == 1, f"Expected 1 article in list after following, got {len(feed_after['articles'])}"

    # Verify that the article in the feed is the one created by user2
    titles_in_feed = [article["title"] for article in feed_after["articles"]]
    assert "Article By Followed" in titles_in_feed, "Feed does not contain the followed user's article"
    assert "Article By Not Followed" not in titles_in_feed, "Feed contains an article from a non-followed user"

    # Optional: Verify that the slug matches the created article
    slugs_in_feed = [article["slug"] for article in feed_after["articles"]]
    assert slug_followed in slugs_in_feed, "Feed does not contain the correct article slug"

    # The test passes if all assertions succeed. Any deviation indicates a defect.
