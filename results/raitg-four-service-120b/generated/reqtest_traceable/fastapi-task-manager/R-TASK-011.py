import uuid

import pytest
import requests

BASE_URL = "http://127.0.0.1:8000"


def test_put_nonexistent_task_returns_404():
    # Uncertainty: the exact path for task resources is assumed to be /tasks/{id}
    non_existent_id = str(uuid.uuid4())
    url = f"{BASE_URL}/tasks/{non_existent_id}"
    payload = {"title": "sample", "description": "test"}  # placeholder payload
    response = requests.put(url, json=payload, timeout=20)
    assert response.status_code == 404, f"Expected 404 for non‑existent task, got {response.status_code}"
