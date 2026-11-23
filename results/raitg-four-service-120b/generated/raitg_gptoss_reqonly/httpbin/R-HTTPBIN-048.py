from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/redirect/5', follow_redirects=True)\nassert resp.status_code == 200\njson_data = resp.get_json()\nassert json_data[\"url\"] == \"http://localhost/get\"\nassert len(resp.history) == 5

from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/redirect/31')\nassert resp.status_code == 404

from httpbin.core import app\nclient = app.test_client()\nresp = client.get('/redirect/30', follow_redirects=True)\nassert resp.status_code == 200\njson_data = resp.get_json()\nassert json_data[\"url\"] == \"http://localhost/get\"\nassert len(resp.history) == 30
