from app import app
client = app.test_client()
payload = {'username':'testuser','password':'Password123','email':'test@example.com'}
response = client.post('/auth/register', json=payload)
assert 200 <= response.status_code < 300, f'Expected 2xx status, got {response.status_code}'
data = response.get_json()
assert 'error' not in data, f'Unexpected error in response: {data}'


from app import app
client = app.test_client()
payload = {'password':'Password123','email':'test@example.com'}  # username omitted
response = client.post('/auth/register', json=payload)
assert 200 <= response.status_code < 300, f'Expected 2xx status, got {response.status_code}'
data = response.get_json()
assert 'error' in data, 'Expected error message in response'
assert data['error'] == 'Username is required.', f'Unexpected error message: {data[\'error\']}'


from app import app
client = app.test_client()
payload = {'username':'','password':'Password123','email':'test@example.com'}  # empty username
response = client.post('/auth/register', json=payload)
assert 200 <= response.status_code < 300, f'Expected 2xx status, got {response.status_code}'
data = response.get_json()
assert 'error' in data, 'Expected error message in response'
assert data['error'] == 'Username is required.', f'Unexpected error message: {data[\'error\']}'
