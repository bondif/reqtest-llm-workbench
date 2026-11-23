import uuid
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _create_user():
    """
    Create a user with a unique username.
    Assumes the service exposes POST /users accepting JSON {"username": "..."}.
    Returns the created user dict.
    """
    username = f"testuser_{uuid.uuid4().hex}"
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"username": username},
        timeout=TIMEOUT,
    )
    # Accept any 2xx success code as per requirement.
    assert resp.status_code // 100 == 2, f"Unexpected status {resp.status_code} when creating user"
    data = resp.json()
    # Expect at least an 'id' and 'username' field; otherwise the test cannot continue.
    assert "id" in data, "User creation response missing 'id'"
    assert "username" in data, "User creation response missing 'username'"
    assert data["username"] == username, "Returned username does not match requested"
    return data


def _create_post(author_id):
    """
    Create a post authored by the given user.
    Assumes the service exposes POST /posts accepting JSON with at least
    {"title": "...", "content": "...", "author_id": <user_id>}.
    Returns the created post dict.
    """
    payload = {
        "title": f"Test Post {uuid.uuid4().hex}",
        "content": "This is a test post body.",
        "author_id": author_id,
    }
    resp = requests.post(
        f"{BASE_URL}/posts",
        json=payload,
        timeout=TIMEOUT,
    )
    assert resp.status_code // 100 == 2, f"Unexpected status {resp.status_code} when creating post"
    data = resp.json()
    assert "id" in data, "Post creation response missing 'id'"
    return data


@pytest.fixture(scope="module")
def test_entities():
    """
    Fixture that creates a user and a post for the tests.
    Returns a dict with keys: user, post.
    """
    user = _create_user()
    post = _create_post(user["id"])
    return {"user": user, "post": post}


def _username_present_in_json(json_obj, username):
    """
    Recursively search for the username string in any value of the JSON object.
    Returns True if found, False otherwise.
    """
    if isinstance(json_obj, dict):
        for v in json_obj.values():
            if _username_present_in_json(v, username):
                return True
    elif isinstance(json_obj, list):
        for item in json_obj:
            if _username_present_in_json(item, username):
                return True
    else:
        return str(json_obj) == username
    return False


def test_posts_index_includes_author_username(test_entities):
    """
    Verify that the index (list) endpoint for posts includes the author's username
    in each returned post representation.
    """
    username = test_entities["user"]["username"]
    resp = requests.get(f"{BASE_URL}/posts", timeout=TIMEOUT)
    assert resp.status_code // 100 == 2, f"Unexpected status {resp.status_code} on GET /posts"
    data = resp.json()
    # Expect a list of posts; if the service returns an object with a 'results' key,
    # fall back to that. This is a defensive check due to lack of OpenAPI detail.
    if isinstance(data, dict) and "results" in data:
        posts = data["results"]
    else:
        posts = data

    assert isinstance(posts, list), "Posts index response is not a list"

    # Find the post we created
    matching_posts = [p for p in posts if p.get("id") == test_entities["post"]["id"]]
    assert matching_posts, "Created post not found in index response"
    post_repr = matching_posts[0]

    # Assert that the username appears somewhere in the post representation.
    assert _username_present_in_json(post_repr, username), (
        f"Username '{username}' not found in post index representation"
    )


def test_post_detail_includes_author_username(test_entities):
    """
    Verify that the detail endpoint for a single post includes the author's username.
    """
    post_id = test_entities["post"]["id"]
    username = test_entities["user"]["username"]
    resp = requests.get(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)
    assert resp.status_code // 100 == 2, f"Unexpected status {resp.status_code} on GET /posts/{post_id}"
    post_detail = resp.json()

    # Assert that the username appears somewhere in the detail representation.
    assert _username_present_in_json(post_detail, username), (
        f"Username '{username}' not found in post detail representation"
    )
