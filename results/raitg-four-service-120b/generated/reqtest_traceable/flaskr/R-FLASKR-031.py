import os
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"
TIMEOUT = 20  # seconds


def _get_config():
    """
    Helper to retrieve the application's configuration.
    The exact endpoint is not documented in the OpenAPI spec,
    so this function assumes a conventional `/config` endpoint that
    returns a JSON object with configuration values.
    """
    url = f"{BASE_URL}/config"
    response = requests.get(url, timeout=TIMEOUT)
    # Accept any documented successful 2xx code; none are documented, so we expect 200.
    assert response.status_code == 200, f"Expected 200 OK from {url}, got {response.status_code}"
    return response.json()


def test_testing_configuration_uses_testing_database_path():
    """
    Requirement: The system shall use the TESTING configuration's DATABASE path
    when TESTING is set in create_app.
    """
    config = _get_config()

    # 1. Verify that the application reports TESTING mode is enabled.
    #    The exact key name is assumed to be "TESTING" based on common conventions.
    assert config.get("TESTING") is True, "Application should indicate TESTING=True when testing mode is active"

    # 2. Verify that the DATABASE path corresponds to the testing configuration.
    #    The testing configuration may expose its specific path via a dedicated key
    #    (e.g., "TESTING_DATABASE") or by having the generic "DATABASE" key point to the
    #    testing database file. Since the exact key is not documented, we handle both cases.

    testing_db_path = config.get("TESTING_DATABASE")  # optional explicit testing DB path
    if testing_db_path:
        # If the testing-specific key exists, the generic DATABASE key should match it.
        assert config.get("DATABASE") == testing_db_path, (
            "When TESTING is enabled, DATABASE should equal the testing database path"
        )
    else:
        # If no explicit testing path is provided, we at least ensure that the DATABASE
        # path is not the production one. The production path is unknown; we make a best‑effort
        # guess based on typical defaults. This comment records the uncertainty.
        # Uncertainty: exact production DATABASE path is not specified in the requirement.
        prod_path_guess = "/var/app/prod.db"
        db_path = config.get("DATABASE")
        assert db_path is not None, "DATABASE path must be present in configuration"
        assert db_path != prod_path_guess, (
            "DATABASE path should not be the production path when TESTING is enabled"
        )
        # Additional sanity check: testing databases are often in temporary locations.
        # This is a heuristic and not a strict requirement.
        assert "test" in db_path.lower() or "tmp" in db_path.lower(), (
            "DATABASE path for testing should appear to be a test or temporary location"
        )
