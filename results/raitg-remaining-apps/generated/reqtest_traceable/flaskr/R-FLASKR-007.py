import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds

def test_login_form_served():
    """
    Verify that the system serves a login form at GET /auth/login.
    """
    url = f"{BASE_URL}/auth/login"
    response = requests.get(url, timeout=TIMEOUT)

    # The operation should return a successful 2xx status code.
    assert 200 <= response.status_code < 300, (
        f"Expected 2xx status code, got {response.status_code}"
    )

    # The response should be an HTML document containing a form.
    content_type = response.headers.get("Content-Type", "")
    assert "text/html" in content_type, (
        f"Expected 'text/html' content type, got '{content_type}'"
    )

    # Basic check for a form element in the HTML.
    # This is a minimal assertion; more detailed checks would require
    # knowledge of the exact form structure, which is not specified.
    assert "<form" in response.text.lower(), (
        "Response does not contain a <form> element."
    )

    # Optional: ensure the form has the expected action and method.
    # If the form uses a different action or method, this assertion may fail.
    # Uncomment the following lines if the exact form structure is known.
    #
    # assert 'action="/auth/login"' in response.text, (
    #     "Form action does not point to /auth/login."
    # )
    # assert 'method="post"' in response.text.lower(), (
    #     "Form method is not POST."
    # )
