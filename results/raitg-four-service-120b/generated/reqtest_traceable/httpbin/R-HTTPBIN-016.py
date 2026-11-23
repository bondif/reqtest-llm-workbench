import pytest
import requests
from typing import List, Set

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def call_status_endpoint(codes: List[int]) -> int:
    """
    Calls the /status/<code> endpoint with a comma‑separated list of codes.
    Returns the HTTP status code of the response.
    """
    code_path = ",".join(str(c) for c in codes)
    url = f"{BASE_URL}/status/{code_path}"
    response = requests.get(url, timeout=TIMEOUT)
    return response.status_code

def test_status_endpoint_random_selection():
    """
    The system shall select one code at random when /status/<code> is called
    with a comma‑separated list.
    """
    # Define a list of distinct status codes to request.
    requested_codes = [200, 404, 500]

    # Perform several calls to increase the chance of observing randomness.
    observed_codes: Set[int] = set()
    for _ in range(5):
        status = call_status_endpoint(requested_codes)
        # Assert that the returned status code is one of the requested ones.
        assert status in requested_codes, (
            f"Returned status {status} not in requested list {requested_codes}"
        )
        observed_codes.add(status)

    # Assert that at least two different status codes were observed,
    # indicating that the selection is not deterministic.
    # (If the implementation always returns the same code, this will fail.)
    assert len(observed_codes) > 1, (
        "Endpoint did not appear to select codes at random; "
        f"only observed {observed_codes}"
    )
