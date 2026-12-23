import uuid
import pytest
import requests

BASE_URL = "http://testserver"

def test_post_task_trims_title_whitespace():
    """
    The system shall trim leading and trailing whitespace from the title on POST /tasks/.
    """
    # Generate a unique title with leading/trailing whitespace
    raw_title = f"  {uuid.uuid4()}  "
    trimmed_title = raw_title.strip()

    # POST a new task with the raw title
    post_url = f"{BASE_URL}/tasks/"
    payload = {"title": raw_title}
    post_response = requests.post(post_url, json=payload, timeout=20)

    # Expect a successful creation (201 Created)
    assert post_response.status_code == 201, f"Unexpected status code: {post_response.status_code}"
    post_data = post_response.json()
    assert "id" in post_data, "Response missing 'id'"
    task_id = post_data["id"]

    # GET the created task to verify title trimming
    get_url = f"{BASE_URL}/tasks/{task_id}"
    get_response = requests.get(get_url, timeout=20)

    # Expect a successful retrieval (200 OK)
    assert get_response.status_code == 200, f"Unexpected status code: {get_response.status_code}"
    get_data = get_response.json()

    # Verify that the title returned by the service is trimmed
    returned_title = get_data.get("title")
    assert returned_title == trimmed_title, (
        f"Title was not trimmed. Expected '{trimmed_title}', got '{returned_title}'"
    )
    # Ensure the returned title is not the raw, untrimmed string
    assert returned_title != raw_title, "Returned title still contains whitespace"

    # Optional: confirm that the returned title is a non-empty string
    assert isinstance(returned_title, str) and returned_title, "Returned title is not a non-empty string"
