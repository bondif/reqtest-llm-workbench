from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/tasks/', json={"title": "Valid"})
assert resp.status_code == 201
payload = resp.json()
assert isinstance(payload, dict)
assert payload.get('title') == "Valid"

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Resolve maxLength for the title field
spec = client.get('/openapi.json').json()
post_schema = spec['paths']['/tasks/']['post']['requestBody']['content']['application/json']['schema']
if '$ref' in post_schema:
    ref_name = post_schema['$ref'].split('/')[-1]
    title_schema = spec['components']['schemas'][ref_name]['properties']['title']
else:
    title_schema = post_schema['properties']['title']
max_len = title_schema.get('maxLength')
assert isinstance(max_len, int) and max_len > 0
title = 'a' * max_len
resp = client.post('/tasks/', json={"title": title})
assert resp.status_code == 201
payload = resp.json()
assert isinstance(payload, dict)
assert payload.get('title') == title
assert len(payload.get('title')) == max_len

from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
# Resolve maxLength for the title field
spec = client.get('/openapi.json').json()
post_schema = spec['paths']['/tasks/']['post']['requestBody']['content']['application/json']['schema']
if '$ref' in post_schema:
    ref_name = post_schema['$ref'].split('/')[-1]
    title_schema = spec['components']['schemas'][ref_name]['properties']['title']
else:
    title_schema = post_schema['properties']['title']
max_len = title_schema.get('maxLength')
assert isinstance(max_len, int) and max_len > 0
title = 'b' * (max_len + 1)
resp = client.post('/tasks/', json={"title": title})
assert resp.status_code == 422
payload = resp.json()
assert isinstance(payload, dict)
# FastAPI validation errors are under 'detail' list; ensure title is mentioned
assert any('title' in str(err).lower() for err in payload.get('detail', []))
