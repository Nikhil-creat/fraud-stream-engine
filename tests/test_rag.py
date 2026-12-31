from fastapi.testclient import TestClient
from app.main import app
from app.rag import search
def test_retrieval_and_agent_fallback():
    assert "cod.md" in search("confirm cash on delivery address")
    r = TestClient(app).post("/api/agent/copilot", json={"question": "shared device ring"}).json()
    assert r["answer"] and "ring.md" in r["sources"]
