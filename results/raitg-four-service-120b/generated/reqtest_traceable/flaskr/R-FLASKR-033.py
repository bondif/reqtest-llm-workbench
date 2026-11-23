import pytest
import requests
import uuid

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def create_unique_post():
    """
    Helper to create a post with unique title and body.
    The endpoint and payload format are assumed based on typical REST conventions.
    Adjust the URL/path and JSON keys if the actual API differs.
    """
    unique_id = uuid.uuid4().hex
    payload = {
        "title": f"Test Title {unique_id}",
        "body": f"Test Body {unique_id}",
    }
    # Assumed endpoint for creating a post
    response = requests.post(f"{BASE_URL}/posts", json=payload, timeout=TIMEOUT)
    # Accept any documented 2xx success code; here we simply require a successful response.
    assert response.status_code // 100 == 2, f"Unexpected status code {response.status_code} on post creation"
    data = response.json()
    # The created resource identifier is assumed to be returned under 'id'.
    # If the API returns it differently, modify accordingly.
    assert "id" in data, "Response JSON does not contain 'id' of the created post"
    return data["id"], payload["title"], payload["body"]


def get_update_form(post_id):
    """
    Helper to retrieve the update form (or equivalent representation) for a given post.
    The endpoint is assumed to be '/posts/{id}/edit' returning JSON with pre-filled fields.
    Adjust if the actual API uses a different path or response format.
    """
    response = requests.get(f"{BASE_URL}/posts/{post_id}/edit", timeout=TIMEOUT)
    # Accept any documented 2xx success code.
    assert response.status_code // 100 == 2, f"Unexpected status code {response.status_code} on fetching edit form"
    return response.json()


def test_update_form_is_prefilled_with_existing_post():
    """
    Requirement: The system shall pre-fill the update form with the existing post's title and body.
    This test creates a post, fetches its edit form, and asserts that the returned payload
    contains the same title and body that were originally stored.
    """
    post_id, expected_title, expected_body = create_unique_post()

    edit_form = get_update_form(post_id)

    # The following assertions are based on the requirement but the exact JSON structure
    # is not documented in the provided OpenAPI spec. Adjust the keys if the API uses
    # different naming (e.g., 'postTitle' instead of 'title').
    assert "title" in edit_form, "Edit form JSON does not contain 'title' field"
    assert "body" in edit_form, "Edit form JSON does not contain 'body' field"

    assert edit_form["title"] == expected_title, (
        f"Edit form title '{edit_form['title']}' does not match expected '{expected_title}'"
    )
    assert edit_form["body"] == expected_body, (
        f"Edit form body '{edit_form['body']}' does not match expected '{expected_body}'"
    )
