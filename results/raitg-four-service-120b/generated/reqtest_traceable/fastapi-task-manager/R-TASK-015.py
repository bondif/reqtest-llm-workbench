import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.fixture(scope="module")
def session():
    """Create a requests session for reuse."""
    with requests.Session() as s:
        yield s

def test_put_sets_completed_true(session):
    """
    Verify that sending a PUT request with {"completed": true}
    results in the resource reflecting completed=true.

    Note: The exact endpoint path is not documented in the provided
    OpenAPI specification (which is empty).  Here we assume the root
    path (\"/\") accepts a PUT operation for the purpose of this test.
    Adjust the URL as needed to match the actual service contract.
    """
    url = f"{BASE_URL}/"  # Uncertainty: endpoint path not specified in spec
    payload = {"completed": True}

    try:
        response = session.put(url, json=payload, timeout=20)
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    # Accept any documented successful 2xx response code.
    # Since the spec is empty, we accept any 2xx status.
    assert 200 <= response.status_code < 300, (
        f"Expected a 2xx success code, got {response.status_code}"
    )

    # The response should indicate that completed is true.
    # If the response body is not JSON, this will raise, causing the test to fail.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert data.get("completed") is True, (
        "Response JSON does not reflect completed=true as required"
    )
