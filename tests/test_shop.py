from fastapi.testclient import TestClient
from app.main import app
def test_accounts_are_isolated_and_history_counts():
    a, b = TestClient(app), TestClient(app)
    key = a.post("/api/shop/signup", json={"name": "A shop", "email": "a@x.in", "password": "longpassword1"}).json()["api_key"]
    b.post("/api/shop/signup", json={"name": "B shop", "email": "b@x.in", "password": "longpassword2"})
    o = {"ref": "1", "phone": "9876543210", "address": "2-14 Main Road Thorrur", "pincode": "506163", "amount": 500}
    assert a.post("/api/shop/orders", json=o).json()["score"] == 0
    assert a.patch("/api/shop/orders/1?status=RETURNED").status_code == 200
    assert a.post("/api/shop/orders", json={**o, "ref": "2"}).json()["score"] >= 30
    assert b.get("/api/shop/orders").json() == [] and b.patch("/api/shop/orders/1?status=DELIVERED").status_code == 404
    assert TestClient(app).get("/api/shop/orders").status_code == 401
    assert TestClient(app).post("/api/shop/orders", json=o, headers={"X-Shop-Key": key}).status_code == 200
    assert a.get("/shop").text.count("<h1>") == 1

def test_bulk_summary_key_and_ai_fallback():
    c = TestClient(app)
    old = c.post("/api/shop/signup", json={"name": "C shop", "email": "c@x.in", "password": "longpassword3"}).json()["api_key"]
    o = {"ref": "9", "phone": "123456", "address": "x", "pincode": "0", "amount": 900}
    assert len(c.post("/api/shop/orders/bulk", json={"orders": [o]}).json()) == 1
    assert c.get("/api/shop/summary").json()["high_risk"] == 1
    assert c.post("/api/shop/key").json()["api_key"] != old
    assert TestClient(app).post("/api/shop/orders", json=o, headers={"X-Shop-Key": old}).status_code == 401
    assert c.post("/api/shop/copilot", json={"question": "help"}).json()["answer"]
    assert "Vaagdevi" in c.get("/about").text
