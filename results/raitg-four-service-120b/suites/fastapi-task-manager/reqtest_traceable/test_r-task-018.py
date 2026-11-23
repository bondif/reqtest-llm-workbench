import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_root_welcome_message():
    """
    Requirement: The system shall serve a welcome message at GET / with HTTP 200.
    """
    response = requests.get(f"{BASE_URL}/", timeout=20)

    # Assert the documented successful status code.
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # The requirement mentions a "welcome message". The exact content is not specified,
    # so we assert that the body is a non‑empty string and, heuristically, contains the word
    # "welcome" (case‑insensitive). If the service returns a different kind of message,
    # this assertion may need adjustment.
    body = response.text
    assert isinstance(body, str), "Response body should be a string"
    assert body.strip() != "", "Response body should not be empty"

    # Heuristic check for the presence of a welcome phrase.
    # This is based on the requirement wording, not on any formal specification.
    assert "welcome" in body.lower(), "Response body does not appear to contain a welcome message"
