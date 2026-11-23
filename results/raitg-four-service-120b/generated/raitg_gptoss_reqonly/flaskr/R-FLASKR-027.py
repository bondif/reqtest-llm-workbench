from flaskr import create_app
import tempfile, os, re
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/register')
assert resp.status_code == 200
html = resp.get_data(as_text=True)
assert re.search(r'<input[^>]*name=["\']username["\']', html)
assert re.search(r'<input[^>]*name=["\']password["\']', html)

from flaskr import create_app
import tempfile, os
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.post('/auth/register')
assert resp.status_code == 405

from flaskr import create_app
import tempfile, os, re
fd, db_path = tempfile.mkstemp()
os.close(fd)
app = create_app({'TESTING': True, 'DATABASE': db_path})
client = app.test_client()
resp = client.get('/auth/register')
assert resp.status_code == 200
html = resp.get_data(as_text=True)
fields = re.findall(r'<input[^>]*name=["\'](?:username|password)["\']', html)
assert len(fields) == 2
