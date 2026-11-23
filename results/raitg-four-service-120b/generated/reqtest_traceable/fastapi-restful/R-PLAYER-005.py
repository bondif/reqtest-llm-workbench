import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

# NOTE: The exact endpoint for retrieving a player by squad number is not documented
# in the provided OpenAPI specification (which is empty). Adjust the `endpoint`
# format below to match the actual service implementation.
ENDPOINT_TEMPLATE = "/players/{squad_number}"  # <-- update if different


@pytest.mark.parametrize("squad_number", [99999])
def test_get_nonexistent_player_returns_404(squad_number):
    """
    Verify that requesting a player with a squad number that does not exist
    results in an HTTP 404 response, as required.
    """
    url = f"{BASE_URL}{ENDPOINT_TEMPLATE.format(squad_number=squad_number)}"
    response = requests.get(url, timeout=20)

    # The requirement explicitly states that a 404 must be returned when no player
    # has the requested squad number.
    assert response.status_code == 404, (
        f"Expected 404 for non‑existent squad number {squad_number}, "
        f"got {response.status_code}"
    )
