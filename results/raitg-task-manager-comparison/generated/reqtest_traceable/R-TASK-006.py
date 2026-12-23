import requests
import pytest

BASE_URL = "http://testserver"

def test_negative_skip_returns_422():
    """
    The system shall respond with HTTP 422 when the skip parameter is negative.
    """
    params = {"skip": -1}
    response = requests.get(f"{BASE_URL}/tasks/", params=params, timeout=20)

    assert response.status_code == 422, f"Expected status code 422, got {response.status_code}"

    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    # The 422 response should contain a validation error detail as per the OpenAPI spec
    assert "detail" in data, "Response JSON missing 'detail' key"
    assert isinstance(data["detail"], list), "'detail' should be a list of validation errors"
