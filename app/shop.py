import hashlib, hmac, json, re, secrets, time
from fastapi import APIRouter, Cookie, Header, HTTPException, Request, Response
from pydantic import BaseModel, Field
from typing import Literal
from .store import db
from .agent import llm

db.executescript("""
CREATE TABLE IF NOT EXISTS shop(id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT, salt TEXT, pw TEXT, apikey TEXT);
CREATE TABLE IF NOT EXISTS session(token TEXT PRIMARY KEY, shop INTEGER, expires REAL);
CREATE TABLE IF NOT EXISTS ord(id INTEGER PRIMARY KEY, shop INTEGER, ref TEXT, phone TEXT, addr TEXT, masked TEXT,
 amount REAL, score INTEGER, reasons TEXT, outcome TEXT DEFAULT 'PENDING', ts REAL, UNIQUE(shop, ref));""")
router = APIRouter(prefix="/api/shop")
fails = {}
sha = lambda v: hashlib.sha256(v.encode()).hexdigest()
pw_hash = lambda pw, salt: hashlib.scrypt(pw.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1).hex()

class Login(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=120)
    password: str = Field(min_length=10, max_length=100)
class Signup(Login):
    name: str = Field(min_length=2, max_length=60)
class Order(BaseModel):
    ref: str = Field(min_length=1, max_length=40)
    phone: str = Field(min_length=6, max_length=20)
    address: str = Field(min_length=1, max_length=300)
    pincode: str = Field(max_length=10)
    amount: float = Field(gt=0, le=10_000_000)
    cod: bool = True

def start_session(request, response, shop):
    token = secrets.token_urlsafe(32)
    db.execute("INSERT INTO session VALUES(?,?,?)", (sha(token), shop, time.time() + 86400 * 7))
    secure = request.headers.get("x-forwarded-proto", request.url.scheme) == "https"
    response.set_cookie("sid", token, httponly=True, samesite="strict", secure=secure, max_age=86400 * 7)

def current(sid: str = "", key: str = ""):
    row = None
    if key: row = db.execute("SELECT id FROM shop WHERE apikey=?", (sha(key),)).fetchone()
    elif sid: row = db.execute("SELECT shop FROM session WHERE token=? AND expires>?", (sha(sid), time.time())).fetchone()
    if not row: raise HTTPException(401, "Please sign in")
    return row[0]

@router.post("/signup")
async def signup(s: Signup, request: Request, response: Response):
    email, salt, key = s.email.lower(), secrets.token_hex(16), "fse_" + secrets.token_urlsafe(24)
    if db.execute("SELECT 1 FROM shop WHERE email=?", (email,)).fetchone(): raise HTTPException(409, "Email already registered")
    cur = db.execute("INSERT INTO shop(email,name,salt,pw,apikey) VALUES(?,?,?,?,?)",
                     (email, s.name, salt, pw_hash(s.password, salt), sha(key)))
    start_session(request, response, cur.lastrowid)
    return {"api_key": key}

@router.post("/login")
async def login(s: Login, request: Request, response: Response):
    email, now = s.email.lower(), time.time()
    recent = [t for t in fails.get(email, []) if now - t < 900]
    if len(recent) >= 5: raise HTTPException(429, "Too many attempts. Try in 15 minutes.")
    row = db.execute("SELECT id,salt,pw FROM shop WHERE email=?", (email,)).fetchone()
    if not row or not hmac.compare_digest(row[2], pw_hash(s.password, row[1])):
        fails[email] = recent + [now]
        raise HTTPException(401, "Wrong email or password")
    start_session(request, response, row[0])
    return {"ok": True}

@router.post("/logout")
async def logout(response: Response, sid: str = Cookie("")):
    db.execute("DELETE FROM session WHERE token=?", (sha(sid),)); response.delete_cookie("sid")
    return {"ok": True}

@router.post("/orders")
async def check(o: Order, sid: str = Cookie(""), x_shop_key: str = Header("")):
    shop = current(sid, x_shop_key)
    salt = db.execute("SELECT salt FROM shop WHERE id=?", (shop,)).fetchone()[0]
    digits = re.sub(r"\D", "", o.phone)[-10:]
    mac = lambda v: hmac.new(salt.encode(), v.encode(), "sha256").hexdigest()
    phone, addr = mac(digits), mac(re.sub(r"\W", "", o.address.lower()) + o.pincode)
    q = lambda sql, *a: db.execute(f"SELECT {sql}", a).fetchone()[0]
    found = []
    returned = q("COUNT(*) FROM ord WHERE shop=? AND phone=? AND outcome='RETURNED' AND ref!=?", shop, phone, o.ref)
    if returned: found.append((45 + 10 * min(returned, 3), f"{returned} earlier returned order(s) from this phone"))
    if q("COUNT(*) FROM ord WHERE shop=? AND phone=? AND ts>? AND ref!=?", shop, phone, time.time() - 86400, o.ref) >= 2:
        found.append((30, "3 or more orders from this phone in 24 hours"))
    if q("COUNT(DISTINCT phone) FROM ord WHERE shop=? AND addr=? AND phone!=?", shop, addr, phone) >= 2:
        found.append((25, "Same address used with several phone numbers"))
    if not re.fullmatch(r"[6-9]\d{9}", digits) or len(set(digits)) < 3: found.append((35, "Phone number looks invalid"))
    if not re.fullmatch(r"[1-9]\d{5}", o.pincode): found.append((25, "PIN code is not valid"))
    if len(o.address.split()) < 4: found.append((20, "Address looks incomplete"))
    avg = q("AVG(amount) FROM ord WHERE shop=? AND ref!=?", shop, o.ref)
    if o.cod and avg and o.amount > 3 * avg: found.append((20, "COD amount is over 3 times your average"))
    score = min(100, sum(w for w, _ in found) if o.cod else sum(w for w, _ in found) // 2)
    reasons = [r for _, r in found]
    db.execute("""INSERT INTO ord(shop,ref,phone,addr,masked,amount,score,reasons,ts) VALUES(?,?,?,?,?,?,?,?,?)
     ON CONFLICT(shop,ref) DO UPDATE SET phone=excluded.phone,addr=excluded.addr,masked=excluded.masked,
     amount=excluded.amount,score=excluded.score,reasons=excluded.reasons""",
     (shop, o.ref, phone, addr, "••••••" + digits[-4:], o.amount, score, json.dumps(reasons), time.time()))
    advice = "Call to confirm before shipping" if score >= 60 else "Verify on WhatsApp" if score >= 30 else "Looks fine to ship"
    return {"ref": o.ref, "score": score, "reasons": reasons, "advice": advice}

@router.get("/orders")
async def orders(sid: str = Cookie("")):
    rows = db.execute("SELECT ref,masked,amount,score,reasons,outcome FROM ord WHERE shop=? ORDER BY ts DESC LIMIT 100", (current(sid),))
    return [dict(zip(("ref", "phone", "amount", "score", "reasons", "outcome"), (*r[:4], json.loads(r[4]), r[5]))) for r in rows]

@router.patch("/orders/{ref}")
async def outcome(ref: str, status: Literal["DELIVERED", "RETURNED"], sid: str = Cookie("")):
    if not db.execute("UPDATE ord SET outcome=? WHERE shop=? AND ref=?", (status, current(sid), ref)).rowcount:
        raise HTTPException(404, "Order not found")
    return {"ok": True}

@router.delete("/account")
async def erase(response: Response, sid: str = Cookie("")):
    shop = current(sid)
    for sql in ("DELETE FROM ord WHERE shop=?", "DELETE FROM session WHERE shop=?", "DELETE FROM shop WHERE id=?"):
        db.execute(sql, (shop,))
    response.delete_cookie("sid")
    return {"ok": True}

class Bulk(BaseModel):
    orders: list[Order] = Field(min_length=1, max_length=100)

@router.post("/orders/bulk")
async def bulk(b: Bulk, sid: str = Cookie(""), x_shop_key: str = Header("")):
    return [await check(o, sid, x_shop_key) for o in b.orders]

@router.get("/summary")
async def summary(sid: str = Cookie("")):
    r = db.execute("""SELECT COUNT(*), COALESCE(SUM(score>=60),0), COALESCE(SUM(outcome='RETURNED'),0),
        COALESCE(SUM(CASE WHEN score>=60 AND outcome='PENDING' THEN amount END),0) FROM ord WHERE shop=?""", (current(sid),)).fetchone()
    return dict(zip(("checked", "high_risk", "returned", "value_at_risk"), r))

@router.post("/key")
async def new_key(sid: str = Cookie("")):
    shop, key = current(sid), "fse_" + secrets.token_urlsafe(24)
    db.execute("UPDATE shop SET apikey=? WHERE id=?", (sha(key), shop))
    return {"api_key": key}

class Ask(BaseModel):
    question: str = Field(min_length=2, max_length=300)

@router.post("/copilot")
async def copilot(a: Ask, sid: str = Cookie("")):
    rows = db.execute("SELECT ref,amount,score,reasons,outcome FROM ord WHERE shop=? ORDER BY ts DESC LIMIT 20", (current(sid),)).fetchall()
    try:
        out = await llm("You advise a small online shop on cash-on-delivery risk. Plain text, under 100 words. "
                        f"Use only these orders (ref, amount, score, reasons, outcome): {rows}. Question: {a.question}")
    except Exception:
        out = None
    return {"answer": out or "The AI model is unavailable. Call customers on orders scoring 60 or more before shipping."}
