import requests
try:
    response = requests.get('https://httpbin.org/status/200')
    assert response.status_code == 200
except Exception as e:
    raise AssertionError(f'Test failed: {e}')

import requests
try:
    response = requests.get('https://httpbin.org/status/abc')
    assert response.status_code == 400
except Exception as e:
    raise AssertionError(f'Test failed: {e}')

import requests
try:
    response = requests.get('https://httpbin.org/status/100')
    assert response.status_code == 100
except Exception as e:
    raise AssertionError(f'Test failed: {e}')
