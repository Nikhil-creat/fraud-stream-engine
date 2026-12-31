import hmac
from typing import Literal
from fastapi import APIRouter, Cookie, HTTPException
from pydantic import BaseModel, Field
from .agent import llm
from .shop import current, pw_hash, sha
from .store import db

router = APIRouter()
FACTS = """Fraud Stream Engine scores synthetic payment attacks on the Dashboard. For shops (/shop): create an account,
check cash-on-delivery orders for a risk score and reasons, upload a CSV, download a report, mark delivered or returned.
Developers (/developers): POST /api/shop/orders with header X-Shop-Key. Privacy (/privacy): phones and addresses are stored
as keyed hashes; accounts can be deleted. Scores are guidance, not proof. There are no payments or paid plans yet."""

async def ask(prompt, fallback):
    try:
        return await llm(prompt) or fallback
    except Exception:
        return fallback

class Help(BaseModel):
    question: str = Field(min_length=2, max_length=300)

@router.post("/api/help/copilot")
async def help_bot(h: Help):
    return {"answer": await ask(f"Answer in under 60 words, plain text, using only these facts. If they do not cover it, say you do not know.\nFACTS: {FACTS}\nQUESTION: {h.question}",
                                "The assistant is unavailable. See the How it works and For shops pages.")}

@router.post("/api/brief/copilot")
async def briefing():
    from .main import alerts
    recent = [(a["risk"], a["rules"], a["amount"]) for a in list(alerts.values())[-25:]]
    if not recent: return {"answer": "No alerts yet. Launch an attack first."}
    return {"answer": await ask(f"Write a 4 line plain-text fraud shift briefing from these alerts (risk, rules, amount): {recent}",
                                f"{len(recent)} recent alerts, highest risk {max(r[0] for r in recent)}. Review critical ones first.")}

class Draft(BaseModel):
    ref: str = Field(pattern=r"^[\w\- ]{1,40}$")
    amount: float = Field(gt=0, le=10_000_000)
    language: Literal["English", "Hindi", "Telugu"] = "English"

@router.post("/api/shop/message/copilot")
async def draft(d: Draft, sid: str = Cookie("")):
    current(sid)
    return {"answer": await ask(f"Write a short polite WhatsApp message in {d.language} asking a customer to reply YES to confirm cash-on-delivery order {d.ref} of Rs {d.amount:g}. Message only.",
                                f"Hello, please reply YES to confirm your cash-on-delivery order {d.ref} of Rs {d.amount:g}.")}

class Password(BaseModel):
    current: str = Field(max_length=100)
    new: str = Field(min_length=10, max_length=100)

@router.post("/api/shop/password")
async def password(p: Password, sid: str = Cookie("")):
    shop = current(sid)
    salt, old = db.execute("SELECT salt,pw FROM shop WHERE id=?", (shop,)).fetchone()
    if not hmac.compare_digest(old, pw_hash(p.current, salt)): raise HTTPException(403, "Current password is wrong")
    db.execute("UPDATE shop SET pw=? WHERE id=?", (pw_hash(p.new, salt), shop))
    db.execute("DELETE FROM session WHERE shop=? AND token!=?", (shop, sha(sid)))
    return {"ok": True}
