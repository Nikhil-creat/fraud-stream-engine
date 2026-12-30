import os, time
from collections import defaultdict, deque
from fastapi.responses import JSONResponse

hits = defaultdict(deque)
if os.getenv("ENV") == "production" and not os.getenv("API_KEY"):
    raise RuntimeError("API_KEY is required in production")

async def middleware(request, call_next):
    if request.method in ("POST", "PATCH"):
        now, q = time.monotonic(), hits[request.client.host if request.client else "?"]
        while q and now - q[0] > 60: q.popleft()
        if len(q) >= int(os.getenv("RATE_LIMIT", "60")):
            return JSONResponse({"detail": "Too many requests"}, 429, {"Retry-After": "60"})
        if request.url.path.endswith(("/copilot", "/investigate")):
            ai = hits["ai"]
            while ai and now - ai[0] > 60: ai.popleft()
            if len(ai) >= 12: return JSONResponse({"detail": "AI limit reached"}, 429, {"Retry-After": "60"})
            ai.append(now)
        q.append(now)
    r = await call_next(request)
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "DENY"
    r.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if request.url.path not in ("/docs", "/redoc"):
        r.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; frame-ancestors 'none'"
    return r
