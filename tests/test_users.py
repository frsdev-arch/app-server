async def test_register_login_me_flow(client):
    resp = await client.post("/api/v1/users", json={"username": "tom", "password": "secret123"})
    assert resp.status_code == 201
    body = resp.json()
    assert body["code"] == 0
    assert body["data"]["username"] == "tom"
    assert "hashed_password" not in body["data"]

    dup = await client.post("/api/v1/users", json={"username": "tom", "password": "secret123"})
    assert dup.status_code == 409
    assert dup.json()["code"] == 10001

    bad = await client.post("/api/v1/auth/login", json={"username": "tom", "password": "wrong"})
    assert bad.status_code == 401
    assert bad.json()["code"] == 10003

    login = await client.post(
        "/api/v1/auth/login", json={"username": "tom", "password": "secret123"}
    )
    assert login.status_code == 200
    token = login.json()["data"]["access_token"]

    me = await client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["data"]["username"] == "tom"

    anon = await client.get("/api/v1/users/me")
    assert anon.status_code == 401
    assert anon.json()["code"] == 40100


async def test_validation_error(client):
    resp = await client.post("/api/v1/users", json={"username": "bob", "password": "123"})

    assert resp.status_code == 422
    body = resp.json()
    assert body["code"] == 42200
    assert body["data"][0]["field"] == "password"
