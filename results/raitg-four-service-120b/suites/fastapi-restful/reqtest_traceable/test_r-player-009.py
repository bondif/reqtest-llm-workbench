import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"


def test_post_players_invalid_body_returns_422():
    # Construct a request body that is expected to fail validation.
    # The Player schema is not provided; an empty JSON object is used
    # as it is unlikely to satisfy any required fields.
    payload = {}
    response = requests.post(f"{BASE_URL}/players/", json=payload, timeout=20)
    assert response.status_code == 422, f"Expected 422 Unprocessable Entity, got {response.status_code}"
