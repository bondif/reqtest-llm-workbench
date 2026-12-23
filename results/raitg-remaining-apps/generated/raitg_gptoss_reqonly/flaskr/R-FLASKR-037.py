from flaskr import app, db, Post
with app.app_context():
    db.session.query(Post).delete()
    db.session.commit()
client = app.test_client()
response = client.get('/')
assert response.status_code == 200
assert b'No posts' in response.data

from flaskr import app, db
original_query = db.session.query

def raise_exception(*args, **kwargs):
    raise Exception('DB error')

# Monkeypatch
try:
    db.session.query = raise_exception
    client = app.test_client()
    response = client.get('/')
    assert response.status_code >= 500
finally:
    db.session.query = original_query

from flaskr import app, db, Post
with app.app_context():
    db.session.query(Post).delete()
    post = Post(title='Boundary Post', body='Boundary body')
    db.session.add(post)
    db.session.commit()
client = app.test_client()
response = client.get('/')
assert response.status_code == 200
assert b'Boundary Post' in response.data
