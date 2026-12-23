import pytest
import requests

BASE_URL = "http://testserver"

def test_root_returns_welcome_message():
    """
    Test that the root endpoint (GET /) returns a 200 status code and a JSON object.
    The OpenAPI spec defines the response as application/json with type object,
    but does not specify the exact structure of the object. Therefore we only
    assert that the response body is a JSON object (i.e., a Python dict).
    """
    url = f"{BASE_URL}/"
    response = requests.get(url, timeout=20)

    # Assert the HTTP status code is 200 as documented
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Assert the response is JSON and the top-level structure is an object
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(data, dict), f"Expected JSON object, got {type(data).__name__}"
    # No further assertions on the content are made because the spec does not
    # specify any required keys or values.
