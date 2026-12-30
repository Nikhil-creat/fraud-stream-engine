import json, os
from fastapi import APIRouter
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response

router = APIRouter(include_in_schema=False)
BASE = os.getenv("SITE_URL", "http://localhost:8000").rstrip("/")
PAGES = {
 "/": ("Home", "Real-time fraud detection demo | Fraud Stream Engine",
  "Inject synthetic payment attacks, see them scored and review AI-drafted fraud reports. A student project.",
  "Catch payment fraud as it happens",
  '<p>Live scoring, anomaly detection and an AI investigator for suspicious payments. Runs on synthetic data.</p><p><a class="cta primary" href="/dashboard">Open the command center</a> <a class="cta" href="/how-it-works">See how it works</a></p><div class="stage" aria-hidden="true"><div class="card">Fraud Stream Engine<p>•••• •••• •••• 4821</p></div></div><div class="grid"><section class="glass"><h2>Stream engine</h2><p>Velocity, impossible travel, card testing and shared-device rules on every transaction.</p></section><section class="glass"><h2>Anomaly model</h2><p>An Isolation Forest flags unusual amounts and timing alongside the rules.</p></section><section class="glass"><h2>AI investigator</h2><p>Retrieves policy notes, drafts a report and waits for a human decision.</p></section></div>'),
 "/dashboard": ("Dashboard", "Live fraud alert dashboard | Fraud Stream Engine",
  "Run five synthetic attack scenarios and investigate the alerts they raise.",
  "Live alert dashboard",
  '<p>Inject an attack, then tap an alert. <a href="/how-it-works">How scoring works</a>.</p><noscript>This dashboard needs JavaScript.</noscript><div class="row"><div>Events<b class="n" id="events">0</b></div><div>Alerts<b class="n" id="alerts">0</b></div><div>High-risk amount<b class="n" id="blocked">0</b></div></div><div class="radar" aria-hidden="true"></div><section class="glass"><h2>Launch an attack</h2><div class="steps" id="pipe" aria-hidden="true"><span>Ingest</span><span>Rules</span><span>Model</span><span>AI</span></div><div id="sim"></div><p id="status" aria-live="polite">Choose a scenario to begin.</p></section><section class="glass"><h2>Live alerts</h2><p id="empty">No alerts yet. Launch an attack above.</p><div id="feed"></div></section><div class="grid"><section class="glass"><h2>Risk timeline</h2><canvas class="chart" id="risk" aria-label="Risk score of recent alerts"></canvas></section><section class="glass"><h2>Top triggered rules</h2><canvas class="chart" id="rules" aria-label="Most frequent rules"></canvas></section></div><div class="grid"><section class="glass"><h2>AI copilot</h2><div class="chips" id="chips"></div><div id="chat" aria-live="polite"></div><input id="q" maxlength="300" placeholder="How should I handle card testing?" aria-label="Question"><button id="send">Ask</button></section></div><dialog id="drawer"><div id="report"></div><p><button id="close">Close</button></p></dialog><script src="/static/app.js" defer></script>'),
 "/how-it-works": ("How it works", "How transactions are scored | Fraud Stream Engine",
  "Rules, anomaly detection, an optional 1D-CNN and AI-drafted reports with human approval.",
  "How a transaction is scored",
  '<div class="layers" aria-hidden="true"><div>Transaction arrives</div><div>Rules check it</div><div>Model looks for anomalies</div><div>AI drafts a report</div><div>A person decides</div></div><img hidden src="/static/flow.svg" width="320" height="300" alt="Flow: a transaction arrives, is scored by rules and anomaly detection, AI drafts a report, then an analyst decides"><p>Rules check velocity, travel distance, card testing and shared devices. An Isolation Forest flags unusual amounts and timing. The AI only drafts; a person decides. <a href="/dashboard">Try it on the dashboard</a>.</p>'),
 "/about": ("About", "Nikhil Chary Sriramoju | Builder of Fraud Stream Engine",
  "Final-year computer science student with machine learning and data analytics internships.",
  "Nikhil Chary Sriramoju",
  '<p>Final-year B.Tech Computer Science and Engineering student at Vaagdevi College of Engineering (2023 to 2027). I built this platform: scoring engine, AI investigator, shop API and cloud deployment.</p><section class="pass"><b>Internships</b><p>Machine Learning Engineer Intern, Yuva Intern (NSDC), Aug to Sep 2026<br>Data Analytics Intern, Thiranex, Jul to Aug 2026</p></section><section class="pass"><b>Certifications</b><ul class="badges"><li>AI-Data Engineering and Cloud Infrastructure Analyst, NASSCOM / Skill India Digital Hub</li><li>AI Fundamentals, IBM SkillsBuild</li><li>AI/ML Engineer Foundation, Reliance Foundation</li></ul></section><section class="pass"><b>Stack behind this site</b><ul class="badges"><li>Python</li><li>FastAPI</li><li>scikit-learn</li><li>Groq LLM</li><li>Docker</li><li>AWS EC2</li><li>GitHub Actions</li></ul></section><p><a class="cta primary" href="https://github.com/Nikhil-creat">GitHub</a> <a class="cta" href="https://in.linkedin.com/in/nikhil-chary-sriramoju-95041b38a">LinkedIn</a></p>'),
 '/shop': ('For shops', 'Fake COD order checker for online shops', 'Check cash-on-delivery orders for warning signs before you ship.', 'Stop risky orders before they ship', '<p>See a risk score and plain reasons for every order. It is a guide, so you decide. <a href="/privacy">Privacy and terms</a>.</p><p id="msg" role="alert"></p><div id="auth" class="glass"><h2>Create your shop account</h2><label>Shop name<input id="name" type="text"></label><label>Email<input id="email" type="email"></label><label>Password (10+ characters)<input id="password" type="password"></label><button class="primary" id="signup">Create account</button> <button id="login">Sign in</button></div><div id="panel" hidden><p id="key"></p><div class="row"><div>Checked<b class="n" id="checked">0</b></div><div>High risk<b class="n" id="high_risk">0</b></div><div>Returned<b class="n" id="returned">0</b></div></div><section class="glass">Value at risk: ₹<b class="n" id="value_at_risk">0</b></section><section class="glass"><h2>Check an order</h2><label>Order number<input id="ref" type="text"></label><label>Customer phone<input id="phone" type="tel"></label><label>Delivery address<input id="address" type="text"></label><label>PIN code<input id="pincode" type="text"></label><label>COD amount in rupees<input id="amount" type="number"></label><button class="primary" id="check">Check risk</button><p id="result" aria-live="polite"></p><a id="wa" class="cta" target="_blank" rel="noopener" hidden>Confirm on WhatsApp</a></section><section class="glass"><h2>AI advisor</h2><label>Question<input id="question" placeholder="Which orders should I call first?"></label><button id="askai">Ask AI</button><p id="answer" aria-live="polite"></p></section><section class="glass"><h2>Automate</h2><p><a href="/static/sample-orders.csv" download>Download 10 sample orders</a> (made-up data), then upload them below.</p><label>Upload CSV (ref, phone, address, pincode, amount; up to 100)<input id="csv" type="file" accept=".csv"></label><button id="export">Download report</button> <button id="newkey">New API key</button></section><div id="list"></div><button id="logout">Sign out</button> <button id="erase">Delete my account</button></div><script src="/static/shop.js" defer></script>'),
 '/developers': ('API', 'Order risk API for developers', 'Score an order with one HTTPS request.', 'Developer API', '<p>Score an order with one request. Get your key by creating a shop account.</p><section class="glass"><div class="tabs"><button data-tab="curl" aria-pressed="true">curl</button><button data-tab="Python" aria-pressed="false">Python</button><button data-tab="JavaScript" aria-pressed="false">JavaScript</button> <button data-copy>Copy</button></div><pre class="code" data-panel="curl">curl -X POST {BASE}/api/shop/orders \\\n  -H \'X-Shop-Key: YOUR_KEY\' \\\n  -H \'Content-Type: application/json\' \\\n  -d \'{"ref":"A100","phone":"9876543210","address":"2-14 Main Road Thorrur","pincode":"506163","amount":799,"cod":true}\'</pre><pre class="code" data-panel="Python" hidden>import requests\n\nr = requests.post(\n    "{BASE}/api/shop/orders",\n    headers={"X-Shop-Key": "YOUR_KEY"},\n    json={\n  "ref": "A100",\n  "phone": "9876543210",\n  "address": "2-14 Main Road Thorrur",\n  "pincode": "506163",\n  "amount": 799,\n  "cod": True\n},\n)\nprint(r.json())</pre><pre class="code" data-panel="JavaScript" hidden>const r = await fetch("{BASE}/api/shop/orders", {\n  method: "POST",\n  headers: {"X-Shop-Key": "YOUR_KEY",\n            "Content-Type": "application/json"},\n  body: JSON.stringify({\n  "ref": "A100",\n  "phone": "9876543210",\n  "address": "2-14 Main Road Thorrur",\n  "pincode": "506163",\n  "amount": 799,\n  "cod": true\n})\n});\nconsole.log(await r.json());</pre></section><section class="glass"><h2>Try it live</h2><textarea id="body" aria-label="Request body">{\n  "ref": "A100",\n  "phone": "9876543210",\n  "address": "2-14 Main Road Thorrur",\n  "pincode": "506163",\n  "amount": 799,\n  "cod": true\n}</textarea><button class="primary" id="run">Send request</button><pre class="code" id="out">The response appears here.</pre></section><section class="glass"><h2>Response fields</h2><p><b>score</b>: 0 to 100.<br><b>reasons</b>: why it scored that way.<br><b>advice</b>: ship, verify or call.</p><p>Errors: 401 bad key, 422 invalid fields, 429 too many requests.</p></section>'),
 '/privacy': ('Privacy', 'Privacy and terms (draft)', 'How order data is handled.', 'Privacy and terms', '<section class="glass"><p>Draft, pending legal review. Phone numbers and addresses are stored as keyed hashes, with the last 4 phone digits for display. Data is not shared between shops. You can delete your account and data at any time.</p><p>Scores are suggestions and can be wrong. The shop is responsible for its decisions and for telling customers how their data is used.</p></section>'),
}

def render(path, label, title, desc, h1, body, status=200):
    body = body.replace("{BASE}", BASE)
    url = BASE + path
    ld = [{"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Fraud Stream Engine",
           "applicationCategory": "DeveloperApplication", "url": url, "description": desc,
           "author": {"@type": "Person", "name": "Nikhil Chary Sriramoju", "url": "https://github.com/Nikhil-creat"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
           {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + p}
           for i, (n, p) in enumerate([("Home", "/")] + ([(label, path)] if path != "/" else []))]}]
    nav = "".join(f'<a href="{p}"{" aria-current=page" if p == path else ""}>{v[0]}</a>' for p, v in PAGES.items())
    crumbs = "" if path == "/" else f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / {label}</nav>'
    seo = '<meta name="robots" content="noindex">' if status == 404 else (
        f'<link rel="canonical" href="{url}"><script type="application/ld+json">{json.dumps(ld)}</script>')
    return HTMLResponse(f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<meta name="description" content="{desc}">{seo}<link rel="icon" href="/static/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/static/og.png">
<meta property="og:image:alt" content="Fraud Stream Engine, real-time fraud detection demo"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/static/style.css"></head><body><script src="/static/fx.js" defer></script><header><a href="/"><strong>Fraud Stream Engine</strong></a><nav aria-label="Main">{nav}</nav></header>
<main>{crumbs}<h1>{h1}</h1>{body}</main><footer>Built by Nikhil Chary Sriramoju. Risk scores are guidance, not proof.</footer></body></html>''', status)

def not_found():
    return render("/404", "Not found", "Page not found | Fraud Stream Engine", "This page does not exist.",
                  "Page not found", '<p>The link may be old or mistyped. <a href="/">Go to the home page</a> or <a href="/dashboard">open the dashboard</a>.</p>', 404)

for p, v in PAGES.items():
    router.add_api_route(p, lambda p=p, v=v: render(p, *v), methods=["GET", "HEAD"])

@router.get("/robots.txt")
def robots(): return PlainTextResponse(f"User-agent: *\nDisallow: /api/\nSitemap: {BASE}/sitemap.xml\n")

@router.get("/sitemap.xml")
def sitemap():
    urls = "".join(f"<url><loc>{BASE}{p}</loc></url>" for p in PAGES)
    return Response(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', media_type="application/xml")

@router.get("/llms.txt")
def llms(): return PlainTextResponse("# Fraud Stream Engine\n\n> Student demo of fraud detection on synthetic data.\n\n## Pages\n" + "".join(f"- [{v[0]}]({BASE}{p}): {v[2]}\n" for p, v in PAGES.items()))

@router.get("/favicon.ico")
def favicon(): return RedirectResponse("/static/favicon.svg")
