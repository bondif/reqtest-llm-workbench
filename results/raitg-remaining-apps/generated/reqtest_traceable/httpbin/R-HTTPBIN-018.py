import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"

def test_basic_auth_success():
    """
    Test that GET /basic-auth/<user>/<passwd> returns 200 and a JSON body
    with authenticated=true when the supplied Basic credentials match.
    """
    user = "testuser"
    passwd = "testpass"
    url = f"{BASE_URL}/basic-auth/{user}/{passwd}"

    # Perform the request with a finite timeout to avoid hanging tests
    response = requests.get(url, auth=(user, passwd), timeout=20)

    # Requirement: HTTP 200 on successful authentication
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Requirement: JSON body with authenticated=true
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert isinstance(data, dict), f"Expected JSON object, got {type(data)}"
    assert data.get("authenticated") is True, (
        f"Expected 'authenticated' to be True, got {data.get('authenticated')}"
    )

    # The service may return additional keys; we do not assert them as they are not
    # documented in the requirement.  If the service omits the 'authenticated' key,
    # the test will fail, which is the intended behavior.
