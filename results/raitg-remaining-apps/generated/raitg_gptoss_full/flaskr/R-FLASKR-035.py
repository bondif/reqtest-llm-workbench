from app import create_app, db, User
app = create_app()
client = app.test_client()
with app.app_context():
    db.session.query(User).filter_by(username='testuser1').delete()
    db.session.commit()
    response = client.post('/register', data={'username': 'testuser1', 'password': 'SecurePass123!'} )
    assert response.status_code == 200 or response.status_code == 201
    user = User.query.filter_by(username='testuser1').first()
    assert user is not None
    assert user.password_hash != 'SecurePass123!'
    assert user.password_hash.startswith('pbkdf2:sha256:')

from app import create_app, db, User
app = create_app()
client = app.test_client()
with app.app_context():
    db.session.query(User).filter_by(username='testuser2').delete()
    db.session.commit()
    response = client.post('/register', data={'username': 'testuser2', 'password': ''} )
    assert response.status_code >= 400 and response.status_code < 500
    user = User.query.filter_by(username='testuser2').first()
    assert user is None

from app import create_app, db, User
app = create_app()
client = app.test_client()
max_len = 128
password = 'a' * max_len
with app.app_context():
    db.session.query(User).filter_by(username='testuser3').delete()
    db.session.commit()
    response = client.post('/register', data={'username': 'testuser3', 'password': password} )
    assert response.status_code == 200 or response.status_code == 201
    user = User.query.filter_by(username='testuser3').first()
    assert user is not None
    assert user.password_hash != password
    assert user.password_hash.startswith('pbkdf2:sha256:')
