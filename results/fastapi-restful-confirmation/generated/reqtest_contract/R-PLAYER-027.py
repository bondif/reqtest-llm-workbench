import uuid
import random
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
POST_PLAYERS_ENDPOINT = f"{BASE_URL}/players/"

@pytest.mark.timeout(30)
def test_create_player_sets_location_header():
    """
    Test that creating a new player returns a 201 status code and sets the
    Location header to /players/{new_id}.
    """
    # Unique test data
    unique_suffix = uuid.uuid4().hex[:8]
    payload = {
        "firstName": f"TestFirst{unique_suffix}",
        "lastName": f"TestLast{unique_suffix}",
        "squadNumber": random.randint(1, 9999),
        "position": "Forward"
    }

    # Send POST request to create a new player
    response = requests.post(
        POST_PLAYERS_ENDPOINT,
        json=payload,
        timeout=20
    )

    # Assert that the response status code is 201 Created
    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"

    # Assert that the Location header is present
    assert "Location" in response.headers, "Location header missing in response"

    # Extract the new player ID from the response body
    response_json = response.json()
    assert "id" in response_json, "Response JSON does not contain 'id' field"
    new_id = response_json["id"]

    # The requirement specifies that the Location header should be
    # exactly '/players/{new_id}'. Some implementations may return an
    # absolute URL; if that occurs, the test will fail, which is
    # intentional to catch non-conformance.
    expected_location = f"/players/{new_id}"
    actual_location = response.headers["Location"]
    assert actual_location == expected_location, (
        f"Expected Location header '{expected_location}', got '{actual_location}'"
    )

    # Optional: Verify that the returned JSON contains the required fields
    for field in ["firstName", "lastName", "squadNumber", "position"]:
        assert field in response_json, f"Missing field '{field}' in response JSON"

    # Note: The test does not delete the created player; cleanup is not
    # required for this single assertion-focused test.
