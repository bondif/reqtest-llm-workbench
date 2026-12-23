import requests, time
url = "http://localhost:8000/tasks"
responses = []
for i in range(59):
    r = requests.get(url)
    responses.append(r.status_code)
    time.sleep(1)
assert all(200 <= code < 300 for code in responses), f"Non-2xx response: {responses}"

import requests, time
url = "http://localhost:8000/tasks"
responses = []
for i in range(61):
    r = requests.get(url)
    responses.append(r.status_code)
    time.sleep(1)
assert any(code >= 400 for code in responses), f"No 4xx response: {responses}"

import requests, time
url = "http://localhost:8000/tasks"
responses = []
for i in range(60):
    r = requests.get(url)
    responses.append(r.status_code)
    time.sleep(1)
assert all(200 <= code < 300 for code in responses), f"Non-2xx response: {responses}"
