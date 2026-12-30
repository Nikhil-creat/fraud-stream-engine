import json, os, pathlib, sqlite3, time
from . import engine

path = os.getenv("DB_PATH", "data/fraud.db")
pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
db = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
db.executescript("""PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS tx(id TEXT PRIMARY KEY, data TEXT);
CREATE TABLE IF NOT EXISTS alert(id TEXT PRIMARY KEY, data TEXT);
CREATE TABLE IF NOT EXISTS audit(ts REAL, action TEXT, alert TEXT, detail TEXT);""")

def add_tx(t):
    return db.execute("INSERT OR IGNORE INTO tx VALUES(?,?)", (t["id"], json.dumps(t))).rowcount == 1

def save_alert(a):
    db.execute("INSERT OR REPLACE INTO alert VALUES(?,?)", (a["id"], json.dumps(a)))

def audit(action, alert, detail):
    db.execute("INSERT INTO audit VALUES(?,?,?,?)", (time.time(), action, alert, detail))

def recent_audit():
    rows = db.execute("SELECT * FROM audit ORDER BY ts DESC LIMIT 100")
    return [dict(zip(("ts", "action", "alert", "detail"), r)) for r in rows]

def restore(alerts, stats):
    """Reload alerts and counters, and rebuild velocity history after a restart."""
    for (d,) in db.execute("SELECT data FROM alert"):
        a = json.loads(d); alerts[a["id"]] = a
    rows = db.execute("SELECT data FROM (SELECT rowid r, data FROM tx ORDER BY rowid DESC LIMIT 5000) ORDER BY r")
    for (d,) in rows:
        engine.score(json.loads(d))
    stats["events"] = db.execute("SELECT COUNT(*) FROM tx").fetchone()[0]
    stats["alerts"] = len(alerts)
    stats["blocked"] = sum(a["amount"] for a in alerts.values() if a["risk"] >= 60)
