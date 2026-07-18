import os
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app


@pytest.fixture()
def client():
    fd, database = tempfile.mkstemp()
    app = create_app({"TESTING": True, "DATABASE": database, "SECRET_KEY": "test-secret"})
    with app.test_client() as client:
        yield client
    os.close(fd)
    os.unlink(database)


def login(client):
    return client.post("/login", data={"username": "demo", "password": "DemoPass123!"}, follow_redirects=True)


def test_login_and_dashboard(client):
    response = login(client)
    assert response.status_code == 200
    assert b"Demo Customer" in response.data


def test_invalid_login(client):
    response = client.post("/login", data={"username": "demo", "password": "bad"}, follow_redirects=True)
    assert b"Invalid username or password" in response.data


def test_transaction_validation(client):
    login(client)
    with client.session_transaction() as session:
        token = session["csrf_token"]
    response = client.post("/transactions/withdrawal", data={"amount": "100000", "csrf_token": token}, follow_redirects=True)
    assert b"Insufficient funds" in response.data
