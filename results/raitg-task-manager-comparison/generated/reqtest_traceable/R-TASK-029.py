import pytest
import requests

BASE_URL = "http://testserver"

def test_create_task_title_exceeds_max_length():
    """
    The system shall respond with HTTP 422 when the title exceeds the maximum length constraint.
    """
    # Title longer than the maximum allowed length of 100 characters
    long_title = "a" * 101
    payload = {"title": long_title}

    response = requests.post(f"{BASE_URL}/tasks/", json=payload, timeout=20)

    # Assert the expected status code
    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"

    # Assert the response contains a validation error detail (documented in the spec)
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert "detail" in data, "Response JSON missing 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list of validation errors"
    # Optional: ensure the error message references the maxLength constraint
    # This is documented behavior, so we can assert it if present
    if data["detail"]:
        # Find a message that mentions 'maxLength'
        messages = [item.get("msg", "") for item in data["detail"] if isinstance(item, dict)]
        assert any("maxLength" in msg for msg in messages), "Validation error does not mention maxLength constraint"
