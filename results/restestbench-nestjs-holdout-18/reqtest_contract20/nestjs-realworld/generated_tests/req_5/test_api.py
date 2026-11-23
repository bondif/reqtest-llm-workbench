import pytest
import requests

BASE_URL = "http://127.0.0.1:3000/api"
TIMEOUT = 20  # seconds

@pytest.mark.timeout(TIMEOUT)
def test_article_deletion_flow():
    # Step 1: Login (or create) user
    login_payload = {
        "user": {
            "email": "deleteuser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        timeout=TIMEOUT
    )
    # Accept either 200 or 201 as successful login
    assert login_resp.status_code in (200, 201), f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_data = login_resp.json()
    assert "user" in login_data, "Login response missing 'user' key"
    assert "token" in login_data["user"], "Login response missing 'token'"
    token = login_data["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Article To Delete",
            "description": "Test article for deletion",
            "body": "This is a test article.",
            "tagList": []
        }
    }
    create_resp = requests.post(
        f"{BASE_URL}/articles",
        json=article_payload,
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert create_resp.status_code == 201, f"Article creation failed: {create_resp.status_code} {create_resp.text}"
    create_data = create_resp.json()
    # The spec defines the response as an object with article fields directly
    assert "slug" in create_data, "Article creation response missing 'slug'"
    slug = create_data["slug"]

    # Step 3: Retrieve the article
    get_resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT
    )
    assert get_resp.status_code == 200, f"Get article failed: {get_resp.status_code} {get_resp.text}"
    get_data = get_resp.json()
    assert "article" in get_data, "Get article response missing 'article' key"
    assert get_data["article"]["slug"] == slug, "Slug mismatch in retrieved article"

    # Step 4: Delete the article
    delete_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}",
        headers=auth_headers,
        timeout=TIMEOUT
    )
    assert delete_resp.status_code == 200, f"Delete article failed: {delete_resp.status_code} {delete_resp.text}"

    # Step 5: Attempt to retrieve the deleted article
    get_after_delete_resp = requests.get(
        f"{BASE_URL}/articles/{slug}",
        timeout=TIMEOUT
    )
    assert get_after_delete_resp.status_code == 200, f"Get after delete failed: {get_after_delete_resp.status_code} {get_after_delete_resp.text}"
    get_after_delete_data = get_after_delete_resp.json()
    # The implementation returns an empty object for deleted articles
    assert get_after_delete_data == {}, f"Expected empty object after deletion, got: {get_after_delete_data}"
