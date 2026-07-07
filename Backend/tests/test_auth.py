"""Authentication flow tests."""
from tests.conftest import register_and_login


def test_register_returns_tokens(client):
    resp = client.post(
        "/auth/register",
        json={"username": "bob", "email": "bob@test.com", "password": "Password1"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["access_token"]
    assert body["user"]["email"] == "bob@test.com"
    assert body["user"]["role"] == "customer"


def test_register_weak_password_rejected(client):
    resp = client.post(
        "/auth/register",
        json={"username": "weak", "email": "weak@test.com", "password": "short"},
    )
    assert resp.status_code == 422


def test_duplicate_email_conflict(client):
    payload = {"username": "cust1", "email": "dupe@test.com", "password": "Password1"}
    client.post("/auth/register", json=payload)
    resp = client.post(
        "/auth/register",
        json={"username": "cust2", "email": "dupe@test.com", "password": "Password1"},
    )
    assert resp.status_code == 409


def test_login_bad_credentials(client):
    resp = client.post("/auth/token", data={"username": "nope@test.com", "password": "x"})
    assert resp.status_code == 401


def test_me_requires_auth(client):
    headers = register_and_login(client)
    resp = client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "alice@test.com"

    assert client.get("/auth/me").status_code == 401
