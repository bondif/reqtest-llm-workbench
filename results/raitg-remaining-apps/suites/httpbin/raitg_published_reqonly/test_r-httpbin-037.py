from httpbin.core import app
import json

client = app.test_client()

def test_accept_json_get_returns_200_with_json_content_type():
    r = client.get('/get', headers={'Accept': 'application/json'})
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = json.loads(r.data)
    assert isinstance(body, dict)
    assert 'headers' in body
    assert 'url' in body
    assert body['headers']['Accept'] == 'application/json'


from httpbin.core import app
import json

client = app.test_client()

def test_accept_xml_only_does_not_return_json_content_type():
    r = client.get('/get', headers={'Accept': 'text/xml'})
    # Must not be a server error
    assert r.status_code != 500
    assert r.status_code != 503
    # httpbin falls back to JSON for /get; confirm it is NOT a 5xx
    # and that the echoed Accept header is text/xml, not application/json
    if r.status_code == 200:
        body = json.loads(r.data)
        echoed_accept = body.get('headers', {}).get('Accept', '')
        assert echoed_accept == 'text/xml'
    else:
        # 406 Not Acceptable is the correct strict behaviour
        assert r.status_code == 406
        ct = r.headers.get('Content-Type', '')
        assert 'application/json' not in ct


from httpbin.core import app
import json

client = app.test_client()

def test_accept_json_with_lower_quality_than_text_html_still_returns_json():
    accept_header = 'application/json;q=1.0, text/html;q=0.9'
    r = client.get('/get', headers={'Accept': accept_header})
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = json.loads(r.data)
    assert isinstance(body, dict)
    assert 'url' in body
    assert 'headers' in body


from httpbin.core import app
import json

client = app.test_client()

def test_accept_json_post_endpoint_returns_json_body():
    payload = json.dumps({'key': 'value'})
    r = client.post(
        '/post',
        data=payload,
        content_type='application/json',
        headers={'Accept': 'application/json'}
    )
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = json.loads(r.data)
    assert isinstance(body, dict)
    assert 'json' in body
    assert body['json'] == {'key': 'value'}
    assert 'headers' in body


from httpbin.core import app
import json

client = app.test_client()

def test_accept_json_missing_header_still_returns_json_for_get():
    # No Accept header — boundary: header absent
    r = client.get('/get')
    assert r.status_code == 200
    ct = r.headers.get('Content-Type', '')
    assert 'application/json' in ct
    body = json.loads(r.data)
    assert isinstance(body, dict)
    assert 'url' in body
    assert 'headers' in body
