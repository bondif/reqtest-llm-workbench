import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"

@pytest.mark.parametrize(
    "path",
    [
        "/nonexistent",
        "/foo/bar",
        "/api/unknown",
        "/random123",
    ],
)
def test_undefined_paths_return_404(path):
    url = f"{BASE_URL}{path}"
    response = requests.get(url, timeout=20)
    assert response.status_code == 404, f"Expected 404 for undefined path {path}, got {response.status_code}"
