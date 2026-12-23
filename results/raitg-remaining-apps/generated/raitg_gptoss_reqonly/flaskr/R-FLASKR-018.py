from app import app
client = app.test_client()
resp = client.post('/1/update', data={'title': 'Valid Title', 'content': 'Some content'})
assert 200 <= resp.status_code < 300, f"Expected 2xx, got {resp.status_code}"

from app import app
client = app.test_client()
resp = client.post('/1/update', data={'content': 'Some content'})
assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
assert resp.get_json()['error'] == 'Title is required.'

from app import app
client = app.test_client()
resp = client.post('/1/update', data={'title': '', 'content': 'Some content'})
assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
assert resp.get_json()['error'] == 'Title is required.'
