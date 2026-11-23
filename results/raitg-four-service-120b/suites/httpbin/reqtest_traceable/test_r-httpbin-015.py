import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_invalid_status_code_path_returns_400():
    # Assumed endpoint that expects an integer status code in the path.
    # The exact path is not documented in the provided OpenAPI spec, so this
    # test uses a plausible pattern based on the requirement description.
    # Adjust the path if the actual service uses a different route.
    url = f"{BASE_URL}/status/not-an-int"
    response = requests.get(url, timeout=20)
    assert response.status_code == 400, f"Expected HTTP 400 for non‑integer status code segment, got {response.status_code}"
