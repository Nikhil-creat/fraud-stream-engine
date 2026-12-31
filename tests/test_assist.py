from fastapi.testclient import TestClient
from app.main import app
def test_ai_routes_and_password():
    c = TestClient(app)
    assert c.post("/api/help/copilot", json={"question": "what is this"}).json()["answer"]
    assert c.post("/api/brief/copilot", json={}).json()["answer"]
    msg = {"ref": "A1", "amount": 500, "language": "Telugu"}
    assert c.post("/api/shop/message/copilot", json=msg).status_code == 401
    c.post("/api/shop/signup", json={"name": "D shop", "email": "d@x.in", "password": "longpassword4"})
    assert c.post("/api/shop/message/copilot", json=msg).json()["answer"]
    assert c.post("/api/shop/password", json={"current": "nope", "new": "anotherpassword"}).status_code == 403
    assert c.post("/api/shop/password", json={"current": "longpassword4", "new": "anotherpassword"}).status_code == 200
    assert TestClient(app).post("/api/shop/login", json={"email": "d@x.in", "password": "anotherpassword"}).status_code == 200
