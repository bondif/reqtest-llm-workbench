import requests
import pytest

BASE_URL = "http://testserver"

def test_root_welcome_message():
    """The system shall serve a welcome message at GET / with HTTP 200."""
    url = f"{BASE_URL}/"
    response = requests.get(url, timeout=20)

    # Assert the documented success status code
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Assert the documented content type
    content_type = response.headers.get("Content-Type", "")
    assert content_type.startswith("application/json"), (
        f"Expected Content-Type to start with 'application/json', got '{content_type}'"
    )

    # Assert the response body is a JSON object (as per the schema)
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert isinstance(data, dict), f"Expected JSON object, got {type(data)}"
