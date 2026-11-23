import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds per request


def test_article_title_description_persistence():
    """
    Test that an article created by a user preserves its title and description
    when retrieved via the API.
    """

    # ---------- Create user ----------
    user_payload = {
        "user": {
            "username": "fieldsuser1",
            "email": "fieldsuser1@test.com",
            "password": "pass123",
        }
    }
    create_user_resp = requests.post(
        f"{BASE_URL}/users",
        json=user_payload,
        timeout=TIMEOUT,
    )
    # The spec allows 201 for successful creation; 422 indicates a problem.
    assert create_user_resp.status_code == 201, (
        f"User creation failed with status {create_user_resp.status_code}: "
        f"{create_user_resp.text}"
    )
    user_data = create_user_resp.json()
    assert "user" in user_data, "Response missing 'user' key after creation"
    token = user_data["user"].get("token")
    assert token, "No token returned after user creation"

    # ---------- Create article ----------
    article_payload = {
        "article": {
            "title": "Test Article Title",
            "description": "Test article description content",
            "body": "Test article body content",
        }
    }
    create_article_resp = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers={"Authorization": f"Token {token}"},
        timeout=TIMEOUT,
    )
    assert create_article_resp.status_code == 201, (
        f"Article creation failed with status {create_article_resp.status_code}: "
        f"{create_article_resp.text}"
    )
    article_data = create_article_resp.json()
    # UnwrappedArticleResponse returns article fields directly
    slug = article_data.get("slug")
    assert slug, "Created article response missing 'slug'"

    # ---------- Retrieve article ----------
    get_article_resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT,
    )
    assert get_article_resp.status_code == 200, (
        f"Get article failed with status {get_article_resp.status_code}: "
        f"{get_article_resp.text}"
    )
    article_response = get_article_resp.json()
    assert "article" in article_response, "Response missing 'article' key"
    article = article_response["article"]

    # ---------- Assertions for title and description ----------
    expected_title = "Test Article Title"
    expected_description = "Test article description content"
    assert article.get("title") == expected_title, (
        f"Article title mismatch: expected '{expected_title}', got '{article.get('title')}'"
    )
    assert article.get("description") == expected_description, (
        f"Article description mismatch: expected '{expected_description}', got '{article.get('description')}'"
    )

    # ---------- Optional: Verify author username ----------
    # This is not required by the specification but can help detect
    # issues where the article is not associated with the correct user.
    author = article.get("author", {})
    assert author.get("username") == "fieldsuser1", (
        f"Article author mismatch: expected 'fieldsuser1', got '{author.get('username')}'"
    )
    # End of test
    # Note: If the service already contains a user with the same username,
    # the user creation will fail with 422. In that case, the test will
    # fail, which is intentional because the requirement explicitly
    # states that the user must be created.
