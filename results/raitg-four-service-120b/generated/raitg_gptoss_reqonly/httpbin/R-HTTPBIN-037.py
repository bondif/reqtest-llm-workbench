from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/get', headers={'Accept': 'application/json'})\nassert resp.status_code == 200\nassert resp.headers.get('Content-Type') == 'application/json'\ndata = resp.get_json()\nassert data['url'] == 'http://localhost/get'\nassert data['args'] == {}

from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/html', headers={'Accept': 'application/json'})\nassert resp.status_code == 200\nassert resp.headers.get('Content-Type').startswith('text/html')

from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/get', headers={'Accept': 'APPLICATION/JSON'})\nassert resp.status_code == 200\nassert resp.headers.get('Content-Type') == 'application/json'\nassert resp.get_json()['url'] == 'http://localhost/get'
