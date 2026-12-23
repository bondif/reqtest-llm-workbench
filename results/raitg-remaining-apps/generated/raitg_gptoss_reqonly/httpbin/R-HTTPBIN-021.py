from httpbin.core import app
client = app.test_client()
n = 3
url = f'/redirect/{n}'
for i in range(n):
    r = client.get(url, follow_redirects=False)
    assert r.status_code == 302
    loc = r.headers['Location']
    assert loc.endswith(f'/redirect/{n-i-1}')
    url = loc
final = client.get(url, follow_redirects=False)
assert final.status_code == 200
assert final.json()['url'].endswith('/get')

from httpbin.core import app
client = app.test_client()
r = client.get('/redirect/-1', follow_redirects=False)
assert r.status_code == 404

from httpbin.core import app
client = app.test_client()
# n=0 case
r0 = client.get('/redirect/0', follow_redirects=False)
assert r0.status_code == 200
assert r0.json()['url'].endswith('/get')
# n=1 case
r1 = client.get('/redirect/1', follow_redirects=False)
assert r1.status_code == 302
loc1 = r1.headers['Location']
assert loc1.endswith('/redirect/0')
final1 = client.get(loc1, follow_redirects=False)
assert final1.status_code == 200
assert final1.json()['url'].endswith('/get')
