import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_post_task_without_description_is_accepted():
    """
    The system shall accept POST /tasks/ payloads without a description field.
    This test sends a minimal payload that omits the 'description' key and
    asserts that the response indicates success (any 2xx status code).
    """
    url = f"{BASE_URL}/tasks/"
    # Unique test data: only a title is provided.
    payload = {
        "title": "Test Task without Description"
        # 'description' field intentionally omitted per requirement.
    }

    response = requests.post(url, json=payload, timeout=20)

    # The OpenAPI spec does not document specific success codes for this endpoint,
    # so we accept any 2xx response as a successful outcome.
    assert 200 <= response.status_code < 300, (
        f"Expected a 2xx success status code, got {response.status_code}. "
        f"Response body: {response.text}"
    )
