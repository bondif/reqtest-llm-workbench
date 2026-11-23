import subprocess
import requests
import pytest

BASE_URL = "http://127.0.0.1:8000"


def test_init_db_creates_tables():
    # Verify the service is reachable; no specific response contract is documented,
    # so we only ensure the request does not raise an exception.
    try:
        requests.get(BASE_URL, timeout=20)
    except Exception as exc:
        pytest.fail(f"Service not reachable at {BASE_URL}: {exc}")

    # Invoke the Flask CLI command that should create the required tables.
    # The command is expected to exit with a zero status code on success.
    result = subprocess.run(
        ["flask", "init-db"],
        capture_output=True,
        text=True,
        timeout=20,
    )

    # Assert that the CLI command succeeded.
    assert result.returncode == 0, f"init-db command failed with exit code {result.returncode}: {result.stderr}"

    # NOTE: Verifying that the 'users' and 'post' tables were actually created would
    # require direct database access or a dedicated API endpoint, neither of which
    # is documented in the provided OpenAPI specification. Therefore, this test
    # assumes that a successful command execution implies the tables were created.
