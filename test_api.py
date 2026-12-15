from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_ok():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"hello": "world and hello coke"}


def test_user_info_multi_error_400():
    r = client.post("/user/user_info", json={
        "name": "张三",
        "email": "not-an-email",
        "mobile": "12345",
    })
    body = r.json()
    assert r.status_code == 400
    assert body["ok"] is False
    fields = {e["field"] for e in body["data"]}
    assert fields == {"email", "mobile", "query"}


def test_path_param_out_of_range_400():
    r = client.get("/basic/name/0")
    body = r.json()
    assert r.status_code == 400
    assert body["data"][0]["field"] == "id"
