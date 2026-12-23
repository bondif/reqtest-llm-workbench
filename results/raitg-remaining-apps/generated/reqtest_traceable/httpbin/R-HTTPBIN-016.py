import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_status_random_selection():
    """
    The system shall select one code at random when /status/<code> is called with a comma-separated list.
    """
    # Unique test data: a list of status codes that the service is expected to support
    codes = [200, 201, 202]
    url = f"{BASE_URL}/status/{','.join(map(str, codes))}"

    # Make multiple requests to test randomness
    responses = []
    for _ in range(10):
        resp = requests.get(url, timeout=20)
        responses.append(resp.status_code)

    # Assert that each response status code is one of the requested codes
    for code in responses:
        assert code in codes, f"Unexpected status code {code} not in requested list {codes}"

    # Assert that at least two distinct status codes were returned
    # Note: randomness may not produce multiple distinct codes in a small number of attempts
    assert len(set(responses)) >= 2, "Random selection did not produce multiple distinct status codes"
