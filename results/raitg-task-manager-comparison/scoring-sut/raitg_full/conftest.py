"""Shared hermetic FastAPI harness for RAITG and ReqTest generated tests."""
import pytest
import requests
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app
import app.main as main
import app.database as database

app.app = main.app
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
database.engine = engine
database.SessionLocal.configure(bind=engine)
main.engine = engine
database.Base.metadata.create_all(bind=engine)
api_client = TestClient(main.app)


def override_db():
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


main.app.dependency_overrides[database.get_db] = override_db


@pytest.fixture(autouse=True)
def fresh_database():
    database.Base.metadata.drop_all(bind=engine)
    database.Base.metadata.create_all(bind=engine)
    yield
    database.Base.metadata.drop_all(bind=engine)
    database.Base.metadata.create_all(bind=engine)


def pytest_pycollect_makemodule(module_path, parent):
    # Some RAITG reference cases are executable scripts with top-level calls;
    # reset before importing each requirement module as in the RAITG scorer.
    database.Base.metadata.drop_all(bind=engine)
    database.Base.metadata.create_all(bind=engine)
    return None


@pytest.fixture
def test_client():
    return api_client


@pytest.fixture
def client_fixture():
    return api_client


@pytest.fixture
def client():
    return api_client


_original_request = requests.sessions.Session.request


def _in_process_request(self, method, url, **kwargs):
    from urllib.parse import urlsplit
    parsed = urlsplit(url)
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query
    return api_client.request(
        method, path, params=kwargs.get("params"), data=kwargs.get("data"),
        json=kwargs.get("json"), headers=kwargs.get("headers"),
        cookies=kwargs.get("cookies"), files=kwargs.get("files"),
        follow_redirects=kwargs.get("allow_redirects", True),
    )


requests.sessions.Session.request = _in_process_request
