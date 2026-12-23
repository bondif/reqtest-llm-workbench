import importlib
import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

def test_testing_config_database_path():
    # Import the application factory and the testing configuration
    app_module = importlib.import_module("app")
    create_app = getattr(app_module, "create_app")
    config_module = importlib.import_module("config")
    TestingConfig = getattr(config_module, "TestingConfig")

    # Create the application with testing enabled
    app = create_app(TESTING=True)

    # Verify that the application is in testing mode
    assert app.testing is True

    # Verify that the database path used by the app matches the testing configuration
    assert app.config["DATABASE"] == TestingConfig.DATABASE

    # Make a simple request to ensure the service is running
    response = requests.get(f"{BASE_URL}/", timeout=20)
    assert response.status_code == 200
