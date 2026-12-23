import requests
import pytest

BASE_URL = "http://testserver"

def test_limit_exceeds_maximum_returns_422():
    """
    The system shall respond with HTTP 422 when the limit parameter exceeds the maximum allowed.
    """
    # The maximum allowed limit is 1000 as per the OpenAPI spec.
    # Use a value that exceeds this maximum to trigger validation.
    params = {"limit": 1001}
    response = requests.get(f"{BASE_URL}/tasks/", params=params, timeout=20)

    # Assert that the status code is 422 Unprocessable Entity.
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # The 422 response should contain a JSON body with a 'detail' field as per the spec.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert isinstance(data, dict), "Response JSON is not a dictionary"
    assert "detail" in data, "Response JSON does not contain 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list of validation errors"
