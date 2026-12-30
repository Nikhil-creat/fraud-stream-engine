import random, time, uuid
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from . import engine, agent

app = FastAPI(title="Fraud Stream Engine")
alerts, clients = {}, set()
stats = {"events": 0, "alerts": 0, "blocked": 0.0}

class Tx(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account: str
    amount: float = Field(gt=0)
    device: str
    new_device: bool = False
    lat: float = Field(17.6, ge=-90, le=90)
    lon: float = Field(79.7, ge=-180, le=180)
    ts: float = Field(default_factory=time.time)

async def ingest(tx: Tx):
    stats["events"] += 1
    a = engine.score(tx.model_dump())
    if a:
        alerts[a["id"]] = a
        stats["alerts"] += 1
        if a["risk"] >= 60: stats["blocked"] += a["amount"]
        for ws in list(clients):
            try: await ws.send_json(a)
            except Exception: clients.discard(ws)
    return a

@app.post("/api/transactions")
async def transaction(tx: Tx): return {"alert": await ingest(tx)}

@app.post("/api/simulate/{kind}")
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

@app.post("/api/alerts/{aid}/investigate")
async def investigate(aid: str):
    if aid not in alerts: raise HTTPException(404, "Alert not found")
    return await agent.investigate(alerts[aid])

@app.websocket("/ws/alerts")
async def ws_alerts(ws: WebSocket):
    await ws.accept(); clients.add(ws)
    try:
        while True: await ws.receive_text()
    except WebSocketDisconnect: clients.discard(ws)

app.mount("/", StaticFiles(directory="static", html=True), name="static")
