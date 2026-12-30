import json, os, re, pathlib, httpx

DOCS = {p.name: p.read_text() for p in pathlib.Path("knowledge").glob("*.md")}

def retrieve(rules, k=2):
    words = {w for r in rules for w in r.lower().split("_")}
    rank = sorted(DOCS, key=lambda n: -len(words & set(re.findall(r"[a-z0-9]+", DOCS[n].lower()))))
    return [{"doc": n, "text": DOCS[n]} for n in rank[:k]]

async def llm(prompt):
    p, model = os.getenv("LLM_PROVIDER", ""), os.getenv("LLM_MODEL", "")
    key = os.getenv("LLM_API_KEY", "")
    if not (p and model and key): return None
    async with httpx.AsyncClient(timeout=30) as c:
        if p == "groq":
            r = await c.post("https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}"},
                json={"model": model, "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status(); return r.json()["choices"][0]["message"]["content"]
        if p == "gemini":
            r = await c.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                headers={"x-goog-api-key": key}, json={"contents": [{"parts": [{"text": prompt}]}]})
            r.raise_for_status(); return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        if p == "anthropic":
            r = await c.post("https://api.anthropic.com/v1/messages",
                headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
                json={"model": model, "max_tokens": 700, "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status(); return "".join(b.get("text", "") for b in r.json()["content"])
    return None

async def investigate(alert):
    docs = retrieve(alert["rules"])
    action = "BLOCK_AND_ESCALATE" if alert["risk"] >= 80 else "TEMP_FREEZE" if alert["risk"] >= 60 else "STEP_UP_MFA"
    facts = json.dumps(alert)
    source = "rule fallback"
    text = f"Account {alert['account']} scored {alert['risk']}/100 on {', '.join(alert['rules'])} for amount {alert['amount']}."
    try:
        out = await llm("You are a fraud analyst. Using only these facts and policies, write a 3 sentence summary "
                        f"and a short draft SAR for human review.\nFACTS: {facts}\nPOLICIES: {json.dumps(docs)}")
        if out: text, source = out, os.getenv("LLM_PROVIDER")
    except Exception as e:
        source = f"rule fallback (LLM error: {type(e).__name__})"
    return {"action": action, "report": text, "source": source,
            "citations": [d["doc"] for d in docs], "needs_human_approval": True}
