from httpbin.core import app
from http import HTTPStatus
client = app.test_client()
r = client.get('/status/418')
assert r.status_code == 418
expected_phrase = HTTPStatus(418).phrase
assert expected_phrase in r.get_data(as_text=True)

from httpbin.core import app
from http import HTTPStatus
client = app.test_client()
r = client.get('/status/200')
assert r.status_code == 200
unexpected_phrase = HTTPStatus(200).phrase
assert unexpected_phrase not in r.get_data(as_text=True)

from httpbin.core import app
from http import HTTPStatus
client = app.test_client()
# lower boundary 400
r_low = client.get('/status/400')
assert r_low.status_code == 400
phrase_low = HTTPStatus(400).phrase
assert phrase_low in r_low.get_data(as_text=True)
# upper boundary 599
r_high = client.get('/status/599')
assert r_high.status_code == 599
phrase_high = HTTPStatus(599).phrase
assert phrase_high in r_high.get_data(as_text=True)
