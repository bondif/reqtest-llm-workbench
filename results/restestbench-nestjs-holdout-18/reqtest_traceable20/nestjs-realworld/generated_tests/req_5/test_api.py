import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request

@pytest.fixture(scope="module")
def session():
    return requests.Session()

def test_article_delete_behavior(session):
    # Unique test data
    username = "deleteuser1"
    email = "deleteuser1@test.com"
    password = "pass123"
    article_title = "Article To Delete"
    article_description = "Test description"
    article_body = "Test body content"

    # 1. Create a new user
    create_user_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    resp = session.post(
        f"{BASE_URL}/users",
        json=create_user_payload,
        timeout=TIMEOUT
    )
    # Accept 201 Created; if user already exists, 422 may be returned
    if resp.status_code == 201:
        user_token = resp.json()["user"]["token"]
    elif resp.status_code == 422:
        # User already exists; attempt to log in
        login_payload = {
            "user": {
                "email": email,
                "password": password
            }
        }
        login_resp = session.post(
            f"{BASE_URL}/users/login",
            json=login_payload,
            timeout=TIMEOUT
        )
        assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.status_code}"
        user_token = login_resp.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected status code when creating user: {resp.status_code}")

    assert isinstance(user_token, str) and user_token, "Token should be a non-empty string"

    auth_headers = {"Authorization": f"Token {user_token}"}

    # 2. Create an article
    create_article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body
        }
    }
    create_resp = session.post(
        f"{BASE_URL}/articles",
        json=create_article_payload,
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.status_code}"
    article_data = create_resp.json()
    slug = article_data.get("slug")
    assert slug, "Slug should be present in the article creation response"

    # 3. Retrieve the article via GET /articles/{slug}
    get_resp = session.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, f"GET article failed: {get_resp.status_code}"
    get_data = get_resp.json()
    # The response is wrapped in an 'article' property
    assert "article" in get_data, "GET article response should contain 'article' key"
    retrieved_article = get_data["article"]
    assert retrieved_article.get("slug") == slug, "Retrieved article slug mismatch"
    assert retrieved_article.get("title") == article_title, "Retrieved article title mismatch"

    # 4. Delete the article
    delete_resp = session.delete(
        f"{BASE_URL}/articles/{slug}",
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert delete_resp.status_code == 200, f"DELETE article failed: {delete_resp.status_code}"

    # 5. Attempt to GET the article again; expect empty object {}
    get_after_delete_resp = session.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT
    )
    assert get_after_delete_resp.status_code == 200, f"GET after delete failed: {get_after_delete_resp.status_code}"
    # The implementation returns an empty object for deleted articles
    assert get_after_delete_resp.json() == {}, "Expected empty object after deleting article"

    # Note: If the service incorrectly returns 404 or non-empty content after deletion,
    # the above assertions will fail, indicating a defect.
