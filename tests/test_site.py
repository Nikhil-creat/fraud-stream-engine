from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app)
def test_pages():
    for p in ["/", "/dashboard", "/how-it-works", "/about"]:
        r = c.get(p); assert r.status_code == 200 and r.text.count("<h1>") == 1 and 'rel="canonical"' in r.text
    for p in ["/robots.txt", "/sitemap.xml", "/llms.txt", "/static/app.js", "/static/og.png", "/static/style.css"]:
        assert c.get(p).status_code == 200
    assert c.get("/nope").status_code == 404 and "Page not found" in c.get("/nope").text
def test_attack_raises_alert():
    c.post("/api/simulate/takeover"); assert c.get("/api/alerts").json()

def test_copilot_and_assets():
    assert c.post("/api/copilot", json={"question": "card testing"}).json()["answer"]
    assert c.get("/static/fx.js").status_code == 200
