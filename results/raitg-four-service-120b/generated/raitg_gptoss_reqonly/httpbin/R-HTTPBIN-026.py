from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?status_code=302')
assert resp.status_code == 302
assert 'Location' in resp.headers

from httpbin.core import app
client = app.test_client()
resp = client.get('/redirect-to?status_code=200')
assert resp.status_code == 400

from httpbin.core import app
client = app.test_client()
# below lower bound
resp_low = client.get('/redirect-to?status_code=299')
assert resp_low.status_code == 400
# at lower bound
resp_lb = client.get('/redirect-to?status_code=300')
assert resp_lb.status_code == 300
assert 'Location' in resp_lb.headers
# at upper bound
resp_ub = client.get('/redirect-to?status_code=399')
assert resp_ub.status_code == 399
assert 'Location' in resp_ub.headers
# above upper bound
resp_high = client.get('/redirect-to?status_code=400')
assert resp_high.status_code == 400
