import random
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_nonexistent_post_endpoints_return_404():
    """
    The system shall respond with HTTP 404 when GET/POST /<id>/update or /<id>/delete references a non-existent post id.
    """
    # Generate a random large integer id that is unlikely to exist.
    # Note: We assume the service uses numeric ids for posts.
    non_existent_id = random.randint(10**6, 10**7 - 1)

    # Define the endpoints to test.
    endpoints = [
        ("GET", f"/{non_existent_id}/update"),
        ("POST", f"/{non_existent_id}/update"),
        ("GET", f"/{non_existent_id}/delete"),
        ("POST", f"/{non_existent_id}/delete"),
    ]

    for method, path in endpoints:
        url = BASE_URL + path
        if method == "GET":
            response = requests.get(url, timeout=20)
        else:  # POST
            # Send an empty JSON payload; the payload is irrelevant for the 404 check.
            response = requests.post(url, json={}, timeout=20)

        # Explicit assertion for each distinct expected behavior.
        assert response.status_code == 404, (
            f"{method} {path} returned {response.status_code} instead of 404"
        )
