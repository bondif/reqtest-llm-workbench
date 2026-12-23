import app
import requests
session = requests.Session()
cookie = requests.cookies.create_cookie(name='test', value='value', domain='httpbin.org')
session.cookies.set_cookie(cookie)
try:
    response = app.get('https://httpbin.org/cookies', cookies=session.cookies)
except AttributeError:
    response = requests.get('https://httpbin.org/cookies', cookies=session.cookies)
assert response.status_code == 200, f\"Expected 200, got {response.status_code}\"
data = response.json()
assert 'test' in data.get('cookies', {}), \"Cookie 'test' not found in response\"

import app
import requests
session = requests.Session()
cookie = requests.cookies.create_cookie(name='test', value='value', domain='example.com')
session.cookies.set_cookie(cookie)
try:
    response = app.get('https://httpbin.org/cookies', cookies=session.cookies)
except AttributeError:
    response = requests.get('https://httpbin.org/cookies', cookies=session.cookies)
assert response.status_code == 200, f\"Expected 200, got {response.status_code}\"
data = response.json()
assert 'test' not in data.get('cookies', {}), \"Cookie 'test' should not be present in response\"

import app
import requests
session = requests.Session()
cookie = requests.cookies.create_cookie(name='test', value='value', domain='HTTPBIN.ORG')
session.cookies.set_cookie(cookie)
try:
    response = app.get('https://httpbin.org/cookies', cookies=session.cookies)
except AttributeError:
    response = requests.get('https://httpbin.org/cookies', cookies=session.cookies)
assert response.status_code == 200, f\"Expected 200, got {response.status_code}\"
data = response.json()
assert 'test' in data.get('cookies', {}), \"Cookie 'test' not found in response\"
