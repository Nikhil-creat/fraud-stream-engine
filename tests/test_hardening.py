from fastapi.testclient import TestClient
from app.main import app
from app import store
c = TestClient(app)
def test_health_headers_validation():
    r = c.get("/health"); assert r.status_code == 200 and r.headers["X-Frame-Options"] == "DENY"
    assert c.post("/api/transactions", json={"account": "<script>", "amount": 5, "device": "d"}).status_code == 422
def test_saved_and_not_duplicated():
    tx = {"id": "same", "account": "B", "amount": 5000, "device": "z", "new_device": True}
    assert c.post("/api/transactions", json=tx).json()["alert"]
    assert c.post("/api/transactions", json=tx).json()["alert"] is None
    alerts, stats = {}, {}
    store.restore(alerts, stats); assert alerts and stats["events"] >= 1
def test_key_required(monkeypatch):
    monkeypatch.setenv("API_KEY", "secret")
    assert c.post("/api/simulate/takeover").status_code == 401

def test_public_demo_needs_no_key(monkeypatch):
    monkeypatch.setenv("API_KEY", "secret"); monkeypatch.setenv("PUBLIC_DEMO", "true")
    assert c.post("/api/simulate/takeover").status_code == 200
    assert c.post("/api/transactions", json={"account": "A", "amount": 1, "device": "d"}).status_code == 401
