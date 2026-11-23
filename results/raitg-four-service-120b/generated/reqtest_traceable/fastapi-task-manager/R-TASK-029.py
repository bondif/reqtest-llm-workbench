import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_title_exceeds_max_length():
    # Uncertainty: The exact endpoint and request schema are not defined in the provided OpenAPI spec.
    # Assuming a POST endpoint at /items that accepts a JSON body with a "title" field.
    url = f"{BASE_URL}/items"
    # Create a title that is intentionally far beyond typical length limits.
    long_title = "A" * 1000
    payload = {"title": long_title}
    response = requests.post(url, json=payload, timeout=20)
    assert response.status_code == 422, f"Expected HTTP 422 when title exceeds max length, got {response.status_code}"
