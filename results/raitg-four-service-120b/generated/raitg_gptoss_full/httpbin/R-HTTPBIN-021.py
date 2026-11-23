from httpbin.core import app
app.testing = True
client = app.test_client()
# step 1: initial redirect (n=3)
r1 = client.get('/redirect/3', follow_redirects=False)
assert r1.status_code == 302
assert r1.headers['Location'] == '/redirect/2'
# step 2: second hop (n=2)
r2 = client.get(r1.headers['Location'], follow_redirects=False)
assert r2.status_code == 302
assert r2.headers['Location'] == '/redirect/1'
# step 3: third hop (n=1) redirects to /get
r3 = client.get(r2.headers['Location'], follow_redirects=False)
assert r3.status_code == 302
assert r3.headers['Location'].endswith('/get')
# final GET to /get
r_final = client.get(r3.headers['Location'], follow_redirects=False)
assert r_final.status_code == 200
json_body = r_final.get_json()
assert isinstance(json_body, dict)
assert json_body['url'].endswith('/get')

from httpbin.core import app
app.testing = True
client = app.test_client()
# n=1 should redirect straight to /get
r = client.get('/redirect/1', follow_redirects=False)
assert r.status_code == 302
assert r.headers['Location'].endswith('/get')
# follow the final hop
r_final = client.get(r.headers['Location'], follow_redirects=False)
assert r_final.status_code == 200
json_body = r_final.get_json()
assert isinstance(json_body, dict)
assert json_body['url'].endswith('/get')

from httpbin.core import app
app.testing = True
client = app.test_client()
# n=0 violates the assert n > 0 and should raise AssertionError
try:
    client.get('/redirect/0')
    assert False, 'Expected AssertionError for n=0'
except AssertionError:
    pass
