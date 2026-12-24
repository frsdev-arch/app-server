async def test_health(client):
    resp = await client.get("/api/v1/health")

    assert resp.status_code == 200
    assert resp.json() == {"code": 0, "message": "ok", "data": {"status": "ok"}}
