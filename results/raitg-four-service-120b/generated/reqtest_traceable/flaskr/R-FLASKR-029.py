import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


@pytest.fixture(scope="session")
def session():
    """
    Returns a requests.Session that will preserve cookies across calls.
    """
    return requests.Session()


def register_user(session, username: str, password: str):
    """
    Attempt to register a new user.

    NOTE: The exact registration endpoint and payload are not documented in the
    provided OpenAPI specification (which is empty). This function assumes that
    a POST to /register with JSON body containing 'username' and 'password'
    creates a new user and returns a 201 (or any 2xx) response on success.
    Adjust the endpoint/path and payload as needed for the actual service.
    """
    url = f"{BASE_URL}/register"
    payload = {"username": username, "password": password}
    response = session.post(url, json=payload, timeout=TIMEOUT)
    # Accept any documented success code; since spec is empty, accept any 2xx.
    assert 200 <= response.status_code < 300, f"User registration failed: {response.status_code}"
    return response


def login_user(session, username: str, password: str):
    """
    Authenticate the user and store session cookies.

    NOTE: The exact login endpoint is not documented. This function assumes a
    POST to /login with JSON body containing 'username' and 'password' that
    returns a 200 (or any 2xx) response on success and sets authentication
    cookies (e.g., session cookie). Adjust as needed.
    """
    url = f"{BASE_URL}/login"
    payload = {"username": username, "password": password}
    response = session.post(url, json=payload, timeout=TIMEOUT)
    assert 200 <= response.status_code < 300, f"Login failed: {response.status_code}"
    return response


def access_protected_endpoint(session):
    """
    Access an endpoint that requires authentication.

    NOTE: The exact protected endpoint is not documented. This function assumes
    that GET /protected is such an endpoint and that a successful request will
    return a 2xx status code. If the service uses a different path, modify this
    function accordingly.
    """
    url = f"{BASE_URL}/protected"
    response = session.get(url, timeout=TIMEOUT)
    return response


def test_flask_g_user_populated(session):
    """
    Verify that the Flask `g.user` attribute is populated for an authenticated
    session on every request.

    The test performs the following steps:
    1. Register a unique user.
    2. Log in as that user to establish an authenticated session.
    3. Make a request to a protected endpoint that requires authentication.
    4. Assert that the request succeeds (any documented 2xx response).

    If `g.user` were not set, the protected endpoint would likely raise an
    internal server error (5xx) or reject the request (e.g., 401). Therefore,
    a successful 2xx response indicates that `g.user` was correctly populated.
    """
    # Use unique test data to avoid collisions.
    username = "test_user_12345"
    password = "SecureP@ssw0rd!"

    # Step 1: Register the user.
    # If the service does not support registration, this step may be skipped
    # or replaced with a pre-existing test account.
    try:
        register_user(session, username, password)
    except AssertionError:
        # If registration fails because the endpoint does not exist, assume the
        # user already exists and continue. This is a known uncertainty.
        pass

    # Step 2: Log in.
    login_user(session, username, password)

    # Step 3: Access a protected endpoint.
    response = access_protected_endpoint(session)

    # Step 4: Assert success.
    assert 200 <= response.status_code < 300, (
        f"Protected endpoint returned unexpected status code: {response.status_code}. "
        "This may indicate that flask.g.user was not populated for the request."
    )
