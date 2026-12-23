import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def find_username_in_post(post: dict, username: str) -> bool:
    """
    Check if the given username appears in the post representation.
    The API may expose the username under various keys; we look for any key
    containing 'username' or an 'author'/'user' sub-dict with a 'username' field.
    """
    # Direct key containing 'username'
    for key, value in post.items():
        if "username" in key.lower() and value == username:
            return True

    # Nested author/user dict
    for key in ("author", "user"):
        if key in post and isinstance(post[key], dict):
            if post[key].get("username") == username:
                return True

    return False


@pytest.fixture
def unique_user():
    """Create a unique user and return its ID and username."""
    username = f"testuser_{uuid.uuid4().hex[:8]}"
    payload = {
        "username": username,
        "email": f"{username}@example.com",
        "password": "password123",
    }
    resp = requests.post(
        f"{BASE_URL}/users",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code // 100 == 2, f"User creation failed: {resp.text}"
    data = resp.json()
    user_id = data.get("id")
    assert user_id is not None, "User ID not returned"
    return {"id": user_id, "username": username}


@pytest.fixture
def unique_post(unique_user):
    """Create a unique post authored by the given user."""
    title = f"Test Post {uuid.uuid4().hex[:8]}"
    payload = {
        "title": title,
        "content": "This is a test post.",
        "author_id": unique_user["id"],
    }
    resp = requests.post(
        f"{BASE_URL}/posts",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code // 100 == 2, f"Post creation failed: {resp.text}"
    data = resp.json()
    post_id = data.get("id")
    assert post_id is not None, "Post ID not returned"
    return {"id": post_id, "title": title, "author_username": unique_user["username"]}


def test_posts_include_author_username_in_index_and_detail(unique_post):
    """
    The system shall join post rows with users so index/detail responses include the author's username.
    """
    # 1. Verify index response includes the author's username
    index_resp = requests.get(
        f"{BASE_URL}/posts",
        timeout=TIMEOUT,
    )
    assert index_resp.status_code // 100 == 2, f"Index request failed: {index_resp.text}"
    posts = index_resp.json()
    assert isinstance(posts, list), "Index response is not a list"

    # Find the created post in the list
    matching_posts = [p for p in posts if p.get("id") == unique_post["id"]]
    assert matching_posts, f"Created post with ID {unique_post['id']} not found in index"
    post_in_index = matching_posts[0]

    # Assert that the username is present and correct
    assert find_username_in_post(
        post_in_index, unique_post["author_username"]
    ), f"Username '{unique_post['author_username']}' not found in index post representation"

    # 2. Verify detail response includes the author's username
    detail_resp = requests.get(
        f"{BASE_URL}/posts/{unique_post['id']}",
        timeout=TIMEOUT,
    )
    assert detail_resp.status_code // 100 == 2, f"Detail request failed: {detail_resp.text}"
    post_detail = detail_resp.json()
    assert isinstance(post_detail, dict), "Detail response is not a dict"

    # Assert that the username is present and correct
    assert find_username_in_post(
        post_detail, unique_post["author_username"]
    ), f"Username '{unique_post['author_username']}' not found in detail post representation"

    # 3. Ensure that the username is not missing in either response
    # (This is implicitly checked by the previous assertions, but we add explicit checks for clarity)
    assert "username" in str(post_in_index).lower(), "Username key missing in index response"
    assert "username" in str(post_detail).lower(), "Username key missing in detail response"

    # 4. Ensure that the username matches the created user
    # (Already verified by find_username_in_post, but we double-check for robustness)
    assert unique_post["author_username"] in str(post_in_index), "Username mismatch in index"
    assert unique_post["author_username"] in str(post_detail), "Username mismatch in detail"
