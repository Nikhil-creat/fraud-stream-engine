import os, random, time, uuid, secrets
from typing import Literal
from fastapi import Depends, Header, Response, FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from . import engine, agent, infra, site, store, hardening, shop, assist, rag
from fastapi.exception_handlers import http_exception_handler
from starlette.exceptions import HTTPException as StarletteHTTPException

alerts, clients = {}, set()
EVENTS, ALERTS = Counter("fraud_events_total", "Transactions"), Counter("fraud_alerts_total", "Alerts", ["severity"])
def lifespan(_):
    store.restore(alerts, stats)
    return infra.start(lambda d: ingest(Tx(**d)), alerts)
app = FastAPI(title="Fraud Stream Engine", lifespan=lifespan)
app.middleware("http")(hardening.middleware)
def public(x_api_key: str = Header("")):
    if os.getenv("PUBLIC_DEMO", "true") != "true": auth(x_api_key)
def auth(x_api_key: str = Header("")):
    key = os.getenv("API_KEY")
    if key and not secrets.compare_digest(x_api_key.encode(), key.encode()): raise HTTPException(401, "Bad API key")
stats = {"events": 0, "alerts": 0, "blocked": 0.0}

class Tx(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account: str = Field(max_length=64, pattern=r"^[\w-]+$")
    amount: float = Field(gt=0)
    device: str = Field(max_length=64, pattern=r"^[\w-]+$")
    new_device: bool = False
    lat: float = Field(17.6, ge=-90, le=90)
    lon: float = Field(79.7, ge=-180, le=180)
    ts: float = Field(default_factory=time.time)

async def ingest(tx: Tx):
    if await infra.duplicate(tx.id): return None
    if not store.add_tx(tx.model_dump()): return None
    stats["events"] += 1; EVENTS.inc()
    a = engine.score(tx.model_dump())
    if a:
        a["status"] = "OPEN"
        alerts[a["id"]] = a; ALERTS.labels(a["severity"]).inc()
        store.save_alert(a)
        await infra.save(a)
        stats["alerts"] += 1
        if a["risk"] >= 60: stats["blocked"] += a["amount"]
        for ws in list(clients):
            try: await ws.send_json(a)
            except Exception: clients.discard(ws)
    return a

@app.post("/api/transactions", dependencies=[Depends(auth)])
async def transaction(tx: Tx): return {"alert": await ingest(tx)}

@app.post("/api/simulate/{kind}", dependencies=[Depends(public)])
async def simulate(kind: str):
    acct, dev, now = f"ACCT-{random.randint(10000,99999)}", uuid.uuid4().hex[:8], time.time()
    base = dict(account=acct, device=dev)
    for i in range(6): await ingest(Tx(**base, amount=random.uniform(20, 60), ts=now-3600+i*300))
    if kind == "velocity": batch = [Tx(**base, amount=40, ts=now+i) for i in range(15)]
    elif kind == "card_testing": batch = [Tx(**base, amount=1, ts=now+i*3) for i in range(8)] + [Tx(**base, amount=900, ts=now+30)]
    elif kind == "travel": batch = [Tx(**base, amount=50, ts=now), Tx(**base, amount=1200, lat=1.35, lon=103.8, ts=now+600)]
    elif kind == "takeover": batch = [Tx(account=acct, device=uuid.uuid4().hex[:8], new_device=True, amount=4800)]
    elif kind == "ring": batch = [Tx(account=f"{acct}-{i}", device=dev, amount=300) for i in range(5)]
    else: raise HTTPException(404, "Unknown scenario")
    for t in batch: await ingest(t)
    return stats

@app.get("/api/alerts")
def feed(): return list(alerts.values())[-50:]

@app.get("/api/stats")
def get_stats(): return stats

@app.post("/api/alerts/{aid}/investigate", dependencies=[Depends(public)])
async def investigate(aid: str):
    if aid not in alerts: raise HTTPException(404, "Alert not found")
    a = alerts[aid]
    past = [{"rules": x["rules"], "verdict": x["status"]} for x in alerts.values()
            if x["id"] != aid and x["status"] != "OPEN" and set(x["rules"]) & set(a["rules"])]
    result = await agent.investigate({**a, "past_cases": past[-3:]})
    store.audit("investigate", aid, result["source"])
    return result

@app.websocket("/ws/alerts")
async def ws_alerts(ws: WebSocket):
    await ws.accept(); clients.add(ws)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect: clients.discard(ws)

@app.patch("/api/alerts/{aid}", dependencies=[Depends(auth)])
async def review(aid: str, status: Literal["CONFIRMED_FRAUD", "FALSE_POSITIVE"]):
    if aid not in alerts: raise HTTPException(404, "Alert not found")
    alerts[aid]["status"] = status
    store.save_alert(alerts[aid]); store.audit("review", aid, status)
    await infra.set_status(aid, status)
    return alerts[aid]

class Question(BaseModel):
    question: str = Field(min_length=2, max_length=300)

@app.post("/api/copilot", dependencies=[Depends(public)])
async def copilot(q: Question):
    docs = agent.retrieve(q.question.upper().replace(" ", "_").split("_"))
    recent = list(alerts.values())[-10:]
    try:
        out = await agent.llm(f"You are a fraud operations copilot. Answer briefly using only this data. "
                              f"Policies: {docs} Recent alerts: {recent} Question: {q.question}")
    except Exception:
        out = None
    return {"answer": out or f"(No AI model connected) Closest policy: {docs[0]['text'] if docs else 'none'} "
                             f"Alerts on record: {len(alerts)}."}

@app.get("/health")
async def health(): store.db.execute("SELECT 1"); return {"status": "ok"}

@app.get("/api/audit", dependencies=[Depends(auth)])
async def audit_log(): return store.recent_audit()

@app.get("/metrics")
def metrics(): return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

app.include_router(shop.router)
app.include_router(assist.router)
app.include_router(rag.router)
app.include_router(site.router)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.exception_handler(StarletteHTTPException)
async def errors(request, exc):
    if exc.status_code == 404 and not request.url.path.startswith("/api/"): return site.not_found()
    return await http_exception_handler(request, exc)
