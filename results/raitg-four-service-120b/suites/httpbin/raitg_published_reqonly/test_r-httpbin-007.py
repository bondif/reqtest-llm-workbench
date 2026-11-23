from httpbin.core import app
client = app.test_client()

def test_put_method_accepted_on_put_endpoint():
    r = client.put('/put', json={"key": "value"})
    assert r.status_code == 200
    body = r.get_json()
    assert isinstance(body, dict)
    assert 'url' in body
    assert body['url'].endswith('/put')
    assert 'json' in body
    assert body['json'] == {"key": "value"}


from httpbin.core import app
client = app.test_client()

def test_get_method_rejected_on_put_endpoint():
    r = client.get('/put')
    assert r.status_code == 405
    assert r.status_code != 200
    assert r.status_code != 404
    assert r.status_code != 400


from httpbin.core import app
client = app.test_client()

def test_all_non_put_methods_rejected_on_put_endpoint():
    non_put_methods = [
        ('POST',    client.post),
        ('DELETE',  client.delete),
        ('PATCH',   client.patch),
    ]
    for method_name, method_fn in non_put_methods:
        r = method_fn('/put')
        assert r.status_code == 405, (
            f"{method_name} /put expected 405, got {r.status_code}"
        )
        assert r.status_code != 200, (
            f"{method_name} /put must not return 200"
        )
    r_head = client.head('/put')
    assert r_head.status_code == 405, (
        f"HEAD /put expected 405, got {r_head.status_code}"
    )
    r_put = client.put('/put')
    assert r_put.status_code == 200, (
        f"PUT /put expected 200, got {r_put.status_code}"
    )
