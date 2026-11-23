import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_user(username: str) -> dict:
    """
    Create a user in the system.

    Assumption: the service exposes POST /users that accepts a JSON payload
    with at least a ``username`` field and returns a JSON object containing an ``id``.
    """
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"username": username},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def create_post(author_id: int, title: str, content: str) -> dict:
    """
    Create a post authored by ``author_id``.

    Assumption: the service exposes POST /posts that accepts a JSON payload
    with ``author_id``, ``title`` and ``content`` fields and returns a JSON object
    containing at least an ``id``.
    """
    resp = requests.post(
        f"{BASE_URL}/posts",
        json={
            "author_id": author_id,
            "title": title,
            "content": content,
        },
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def update_post(post_id: int, user_id: int, new_title: str, new_content: str) -> requests.Response:
    """
    Attempt to update a post.

    Assumption: the service uses a header ``X-User-Id`` to identify the
    acting user for the request. The endpoint is PUT /posts/{post_id}.
    """
    return requests.put(
        f"{BASE_URL}/posts/{post_id}",
        json={"title": new_title, "content": new_content},
        headers={"X-User-Id": str(user_id)},
        timeout=TIMEOUT,
    )


@pytest.fixture(scope="module")
def users():
    """
    Create two distinct users: one will be the author, the other will attempt
    an unauthorized update.
    """
    author = create_user("author_user")
    other = create_user("other_user")
    return {"author": author, "other": other}


def test_update_post_not_author_forbidden(users):
    """
    The system shall respond with HTTP 403 Forbidden when a user attempts to
    update a post they did not author.
    """
    author_id = users["author"]["id"]
    other_id = users["other"]["id"]

    # Create a post authored by the first user.
    post = create_post(
        author_id=author_id,
        title="Original Title",
        content="Original content.",
    )
    post_id = post["id"]

    # Attempt to update the post as the second (non‑author) user.
    resp = update_post(
        post_id=post_id,
        user_id=other_id,
        new_title="Hacked Title",
        new_content="Hacked content.",
    )

    # Requirement: must receive HTTP 403 Forbidden.
    assert resp.status_code == 403, f"Expected 403 Forbidden, got {resp.status_code}"
