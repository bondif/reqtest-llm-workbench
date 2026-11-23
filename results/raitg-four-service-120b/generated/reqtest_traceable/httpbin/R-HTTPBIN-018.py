import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_basic_auth_success():
    # Unique test credentials
    user = "unique_user_123"
    passwd = "unique_pass_456"

    url = f"{BASE_URL}/basic-auth/{user}/{passwd}"
    response = requests.get(url, auth=(user, passwd), timeout=20)

    # Requirement: HTTP 200 on successful authentication
    assert response.status_code == 200, f"Expected status 200, got {response.status_code}"

    # Requirement: JSON body must contain authenticated=true
    json_body = response.json()
    assert "authenticated" in json_body, "Response JSON missing 'authenticated' key"
    assert json_body["authenticated"] is True, f"Expected authenticated=true, got {json_body.get('authenticated')}"
    
    # Note: The requirement does not specify any additional fields in the response;
    # additional content is not asserted to avoid testing undocumented behavior.
