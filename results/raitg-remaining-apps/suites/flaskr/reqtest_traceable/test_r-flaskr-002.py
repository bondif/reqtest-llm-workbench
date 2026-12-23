import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_registration_form_served():
    """
    The system shall serve a registration form at GET /auth/register.
    """
    url = f"{BASE_URL}/auth/register"
    response = requests.get(url, timeout=20)

    # Assert that the endpoint responds with a successful 2xx status code.
    assert 200 <= response.status_code < 300, (
        f"Expected a 2xx status code, got {response.status_code}"
    )

    # Assert that the response contains a form element.
    # We assume the registration form is served as HTML containing a <form> tag.
    # If the form is served in a different format (e.g., JSON), this assertion
    # would need to be adapted accordingly.
    assert "<form" in response.text.lower(), (
        "Response does not contain a <form> element, "
        "which is required for the registration form."
    )
