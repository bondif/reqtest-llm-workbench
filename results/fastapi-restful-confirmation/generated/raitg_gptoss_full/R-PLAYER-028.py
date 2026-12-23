from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
r = client.get('/players/')
assert r.status_code == 200
assert isinstance(r.json(), list)

from main import app
from fastapi.testclient import TestClient
client = TestClient(app)
player = {"firstName":"John","middleName":"A","lastName":"Doe","dateOfBirth":"1990-01-01","squadNumber":2000,"position":"Forward","abbrPosition":"FW","team":"TeamA","league":"League1","starting11":True}
r1 = client.post('/players/', json=player)
assert r1.status_code == 201
r2 = client.post('/players/', json=player)
assert r2.status_code == 409
r3 = client.delete('/players/squadnumber/2000')
assert r3.status_code == 204

from databases.player_database import generate_async_session
import asyncio
async def get_column_count():
    async with generate_async_session() as session:
        result = await session.execute("PRAGMA table_info(players)")
        rows = result.fetchall()
        return len(rows)
count = asyncio.run(get_column_count())
assert count == 11
