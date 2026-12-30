import math, os, statistics, uuid
from collections import defaultdict, deque
from .anomaly import unusual

history = defaultdict(lambda: deque(maxlen=64))
devices = defaultdict(set)
seen = deque(maxlen=10000)
session = None
if os.path.exists("ml/model.onnx"):
    import onnxruntime as ort
    session = ort.InferenceSession("ml/model.onnx")

def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (*a, *b))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 12742 * math.asin(math.sqrt(h))

def cnn_score(events):
    if not session: return None
    import numpy as np
    x = np.zeros((1, 3, 16), dtype="float32")
    ev = events[-16:]
    for i, e in enumerate(ev):
        j = 16 - len(ev) + i
        prev = ev[i-1] if i else e
        x[0, :, j] = [math.log1p(e["amount"]) / 10, min(e["ts"]-prev["ts"], 3600) / 3600, float(e["new_device"])]
    return float(session.run(None, {"x": x})[0].ravel()[0])

def score(tx):
    if tx["id"] in seen: return None
    seen.append(tx["id"])
    h = history[tx["account"]]
    rules = []
    if sum(tx["ts"] - e["ts"] <= 60 for e in h) >= 10: rules.append(("VELOCITY_60S", 70))
    if len(h) >= 5:
        a = [e["amount"] for e in h]
        z = (tx["amount"] - statistics.mean(a)) / max(statistics.pstdev(a), 1)
        if z > 4: rules.append(("AMOUNT_OUTLIER", 40))
    if h:
        p = h[-1]
        d = km((p["lat"], p["lon"]), (tx["lat"], tx["lon"]))
        hours = max(tx["ts"] - p["ts"], 1) / 3600
        if d > 500 and d / hours > 900: rules.append(("IMPOSSIBLE_TRAVEL", 75))
    if sum(e["amount"] <= 2 for e in list(h)[-8:]) >= 5: rules.append(("CARD_TESTING", 70))
    if tx["new_device"] and tx["amount"] > 1000: rules.append(("NEW_DEVICE_HIGH_VALUE", 65))
    if h and unusual(tx["amount"], tx["ts"] - h[-1]["ts"]): rules.append(("ANOMALY", 30))
    devices[tx["device"]].add(tx["account"])
    if len(devices[tx["device"]]) >= 4: rules.append(("SHARED_DEVICE_RING", 75))
    h.append(tx)
    rule = min(100, max((w for _, w in rules), default=0) + 8 * max(len(rules) - 1, 0))
    cnn = cnn_score(list(h))
    risk = rule if cnn is None else round(0.7 * rule + 30 * cnn)
    if risk < 45: return None
    sev = "CRITICAL" if risk >= 80 else "HIGH" if risk >= 60 else "MEDIUM"
    return {"id": "ALT-" + uuid.uuid4().hex[:6], "account": tx["account"], "amount": tx["amount"],
            "risk": risk, "severity": sev, "rules": [r for r, _ in rules], "cnn": cnn}
