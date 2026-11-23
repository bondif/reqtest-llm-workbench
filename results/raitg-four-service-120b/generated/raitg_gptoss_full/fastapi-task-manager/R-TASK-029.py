from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
short_title = 'ShortTask'  # length 10
payload = {
    "title": short_title,
    "description": "A valid short description",
    "completed": False
}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body["title"] == short_title
assert json_body["description"] == "A valid short description"
assert json_body["completed"] is False
assert isinstance(json_body["id"], int) and json_body["id"] > 0

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
max_len = 100
title_100 = 'A' * max_len
payload = {"title": title_100, "description": None, "completed": False}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 201
json_body = resp.json()
assert json_body["title"] == title_100
assert len(json_body["title"]) == max_len
assert json_body["completed"] is False

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
invalid_title = 'B' * 101  # exceeds max_length of 100
payload = {"title": invalid_title, "description": "Too long title", "completed": False}
resp = client.post('/tasks/', json=payload)
assert resp.status_code == 422
err_detail = resp.json().get('detail')
assert isinstance(err_detail, list) and len(err_detail) > 0
first_err = err_detail[0]
assert first_err.get('type') == 'value_error.any_str.max_length'
assert 'title' in str(first_err.get('loc'))
