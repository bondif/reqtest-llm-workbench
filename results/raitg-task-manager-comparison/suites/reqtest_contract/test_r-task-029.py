import pytest
import requests

BASE_URL = "http://testserver"

def test_create_task_title_exceeds_max_length():
    """
    The system shall respond with HTTP 422 when the title exceeds the maximum length constraint.
    """
    # The OpenAPI spec does not specify a maximum length for the title field, but the
    # requirement explicitly states that a maximum length constraint exists.  We therefore
    # send a title that is intentionally very long to trigger the validation error.
    long_title = "x" * 1000  # 1000 characters, assumed to exceed the maximum allowed length

    payload = {"title": long_title}
    response = requests.post(
        f"{BASE_URL}/tasks/",
        json=payload,
        timeout=20,
    )

    assert response.status_code == 422, (
        f"Expected status code 422 for overly long title, got {response.status_code}. "
        f"Response body: {response.text}"
    )
