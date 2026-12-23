from app import app
client = app.test_client()
with client.session_transaction() as sess:
    sess['user_id'] = 1
response = client.get('/auth/logout')
assert response.status_code == 302
assert response.headers['Location'] == '/'
with client.session_transaction() as sess:
    assert 'user_id' not in sess

from app import app
client = app.test_client()
response = client.post('/auth/logout')
assert response.status_code == 405

from app import app
client = app.test_client()
with client.session_transaction() as sess:
    sess.clear()
response = client.get('/auth/logout')
assert response.status_code == 302
assert response.headers['Location'] == '/'
with client.session_transaction() as sess:
    assert len(sess) == 0
