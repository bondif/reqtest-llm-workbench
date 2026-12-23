import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_get_includes_query_params():
    """
    Verify that client-supplied query parameters are returned under the 'args' key
    in the JSON response body of GET /get.
    """
    # Unique test data
    params = {"param1": "foo", "param2": "bar"}

    # Perform the request with a finite timeout
    response = requests.get(f"{BASE_URL}/get", params=params, timeout=20)

    # Assert that the response status code indicates success (any 2xx)
    assert 200 <= response.status_code < 300, f"Unexpected status code: {response.status_code}"

    # Assert that the response body is valid JSON
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # Assert that the 'args' key exists in the response body
    assert "args" in data, "'args' key missing from response body"

    # Assert that the 'args' value is a dictionary
    assert isinstance(data["args"], dict), "'args' value is not a dictionary"

    # Assert that the 'args' dictionary contains exactly the query parameters sent
    assert data["args"] == params, f"Expected args {params}, got {data['args']}"
