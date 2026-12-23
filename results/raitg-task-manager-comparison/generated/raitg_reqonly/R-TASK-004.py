import asyncio
import httpx
from app import app

async def run():
    async with httpx.AsyncClient(app=app, base_url="http://test") as client:
        resp = await client.get("/tasks/")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        data = resp.json()
        assert isinstance(data, list), f"Expected list, got {type(data)}"
        print("Test passed")

asyncio.run(run())

import asyncio
import httpx
from app import app

async def run():
    async with httpx.AsyncClient(app=app, base_url="http://test") as client:
        resp = await client.get("/tasks/?skip=abc")
        assert resp.status_code == 400, f"Expected 400, got {resp.status_code}"
        print("Test passed")

asyncio.run(run())

import asyncio
import httpx
from app import app

async def run():
    async with httpx.AsyncClient(app=app, base_url="http://test") as client:
        resp = await client.get("/tasks/?limit=0")
        assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
        data = resp.json()
        assert isinstance(data, list), f"Expected list, got {type(data)}"
        assert len(data) == 0, f"Expected empty list, got {len(data)} items"
        print("Test passed")

asyncio.run(run())
