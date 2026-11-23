from httpbin.core import app\nclient = app.test_client()\nresp = client.patch('/patch', json={"key":"value"})\nassert resp.status_code == 200\nassert resp.is_json\npayload = resp.get_json()\nassert payload.get('json') == {"key":"value"}\nassert payload.get('url').endswith('/patch')

from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/patch')\nassert resp.status_code == 405\nassert b'Method Not Allowed' in resp.data

from httpbin.core import app\nclient = app.test_client()\nresp = client.head('/patch')\nassert resp.status_code == 405\nassert resp.headers.get('Allow') == 'PATCH'
