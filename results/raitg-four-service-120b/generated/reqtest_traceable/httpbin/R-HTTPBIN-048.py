import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def is_success_status(code: int) -> bool:
    """Return True if the HTTP status code is a successful 2xx code."""
    return 200 <= code < 300


@pytest.mark.parametrize("n", [1, 15, 30])
def test_redirect_accepts_valid_n(n):
    """
    The system shall accept /redirect/<n> with n in the range 1..30 inclusive.
    Verify that a successful (2xx) response is returned for valid values.
    """
    url = f"{BASE_URL}/redirect/{n}"
    response = requests.get(url, timeout=TIMEOUT)
    assert is_success_status(response.status_code), (
        f"Expected a 2xx response for n={n}, got {response.status_code}"
    )


@pytest.mark.parametrize("n", [31, 100])
def test_redirect_rejects_n_above_range(n):
    """
    The system shall reject values of n above the inclusive range 1..30.
    Verify that a non‑2xx response is returned for out‑of‑range values.
    """
    url = f"{BASE_URL}/redirect/{n}"
    response = requests.get(url, timeout=TIMEOUT)
    # Uncertainty: the exact error status code is not documented; we only require it not to be 2xx.
    assert not is_success_status(response.status_code), (
        f"Expected a non‑2xx response for n={n}, got {response.status_code}"
    )
