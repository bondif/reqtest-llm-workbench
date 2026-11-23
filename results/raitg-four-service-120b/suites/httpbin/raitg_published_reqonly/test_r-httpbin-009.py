from httpbin.core import app
client = app.test_client()

def test_patch_method_returns_200_with_payload():
    r = client.patch('/patch', json={'key': 'value'},
                     content_type='application/json')
    assert r.status_code == 200
    body = r.get_json()
    assert isinstance(body, dict)
    assert 'url' in body
    assert body['url'] == 'http://localhost/patch'
    assert 'json' in body
    assert body['json'] == {'key': 'value'}


from httpbin.core import app
client = app.test_client()

def test_get_on_patch_endpoint_returns_405():
    r = client.get('/patch')
    assert r.status_code == 405
    assert r.status_code != 404
    assert r.status_code != 400
    assert r.status_code != 200


from httpbin.core import app
client = app.test_client()

def test_post_put_delete_head_on_patch_endpoint_return_405():
    disallowed = [
        client.post('/patch'),
        client.put('/patch'),
        client.delete('/patch'),
        client.head('/patch'),
    ]
    for resp in disallowed:
        assert resp.status_code == 405


from httpbin.core import app
client = app.test_client()

def test_options_on_patch_endpoint_boundary_method():
    r = client.options('/patch')
    # OPTIONS may return 200 (Flask CORS preflight) or 405.
    # Either way, if an Allow header is present it MUST list PATCH.
    if r.status_code == 200:
        allow = r.headers.get('Allow', '')
        assert 'PATCH' in allow
    else:
        assert r.status_code == 405
        assert r.status_code != 404
        assert r.status_code != 400


from httpbin.core import app
client = app.test_client()

def test_patch_adjacent_status_codes_not_returned_for_wrong_method():
    r = client.get('/patch')
    assert r.status_code == 405
    assert r.status_code != 404
    assert r.status_code != 406
    r2 = client.post('/patch')
    assert r2.status_code == 405
    assert r2.status_code != 404
    assert r2.status_code != 406


from httpbin.core import app
client = app.test_client()

def test_patch_positive_status_not_405_and_negative_not_200():
    r_ok = client.patch('/patch')
    assert r_ok.status_code == 200
    assert r_ok.status_code != 405
    body = r_ok.get_json()
    assert body is not None
    assert 'url' in body

    r_bad = client.get('/patch')
    assert r_bad.status_code == 405
    assert r_bad.status_code != 200
