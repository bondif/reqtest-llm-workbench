import requests
import pytest

BASE_URL = "http://testserver"

def test_skip_negative_returns_422():
    """
    Test that the service returns HTTP 422 when the 'skip' query parameter is negative.
    This verifies the requirement: "The system shall respond with HTTP 422 when the skip parameter is negative."
    """
    # Send a GET request to /tasks/ with a negative skip value.
    # The OpenAPI spec defines 'skip' as an optional integer query parameter.
    # A negative value is outside the expected non-negative range, so the service should
    # respond with a 422 Validation Error.
    response = requests.get(
        f"{BASE_URL}/tasks/",
        params={"skip": -1},
        timeout=20  # Ensure the request does not hang indefinitely.
    )

    # Assert that the response status code is 422 as specified by the errorResponses section.
    assert response.status_code == 422, (
        f"Expected status code 422 for negative skip, got {response.status_code}. "
        f"Response body: {response.text}"
    )
