import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


@pytest.fixture
def base_url() -> str:
    """Return the base URL for the service."""
    return BASE_URL


def test_post_player_without_nickname(base_url: str) -> None:
    """
    The system shall accept POST /players/ payloads without a nickname field
    and treat nickname as optional.

    This test sends a valid player payload that omits the nickname field
    (which is not defined in the OpenAPI schema) and verifies that the
    service responds with a 201 Created status and returns the expected
    fields.  The absence of a nickname field in the request should not
    cause validation errors or alter the response.
    """
    # Construct a payload with only the required fields.
    payload = {
        "firstName": "John",
        "lastName": "Doe",
        "squadNumber": random.randint(1000, 9999),
        "position": "Forward",
    }

    # Send the POST request with a finite timeout.
    response = requests.post(
        f"{base_url}/players/",
        json=payload,
        timeout=20,
    )

    # The service should accept the payload and return a 201 Created.
    assert response.status_code == 201, (
        f"Expected status 201, got {response.status_code} with body {response.text}"
    )

    data = response.json()

    # Verify that the response contains the required fields.
    assert "id" in data, "Response missing 'id' field"
    assert data["firstName"] == payload["firstName"]
    assert data["lastName"] == payload["lastName"]
    assert data["squadNumber"] == payload["squadNumber"]
    assert data["position"] == payload["position"]

    # The nickname field is not part of the schema; it should not appear
    # in the response.  The test does not assert its presence when
    # omitted, only that its absence does not cause an error.
    assert "nickname" not in data, "Unexpected 'nickname' field in response"
