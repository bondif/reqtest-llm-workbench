import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


@pytest.mark.parametrize(
    "status_code",
    [301, 302, 303, 307, 308],
)
def test_redirect_to_honors_status_code(status_code):
    """
    Verify that the /redirect-to endpoint respects the 'status_code' query parameter
    and returns the exact HTTP status code requested.
    """
    url = f"{BASE_URL}/redirect-to"
    try:
        response = requests.get(
            url,
            params={"status_code": status_code},
            timeout=20,
            allow_redirects=False,  # we want to inspect the raw redirect response
        )
    except requests.RequestException as exc:
        pytest.fail(f"Request to {url} failed: {exc}")

    # The service must return the requested redirect status code.
    assert response.status_code == status_code, (
        f"Expected status code {status_code} but got {response.status_code}"
    )
    # Uncertainty: the requirement does not specify the presence or format of the
    # 'Location' header, so we do not assert on it.
