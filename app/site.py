import json, os
from fastapi import APIRouter
from fastapi.responses import HTMLResponse, PlainTextResponse, RedirectResponse, Response

router = APIRouter(include_in_schema=False)
BASE = os.getenv("SITE_URL", "http://localhost:8000").rstrip("/")
PAGES = {
 "/": ("Home", "Real-time fraud detection demo | Fraud Stream Engine",
  "Inject synthetic payment attacks, see them scored and review AI-drafted fraud reports. A student project.",
  "Catch payment fraud as it happens",
  '<p>Live scoring, anomaly detection and an AI investigator for suspicious payments. Runs on synthetic data.</p><p><a class="cta primary" href="/dashboard">Open the command center</a> <a class="cta" href="/how-it-works">See how it works</a></p><div class="stage" aria-hidden="true"><div class="cube"><i>Rules</i><i>ML</i><i>AI agent</i><i>RAG</i><i>Audit</i><i>API</i></div></div><div class="grid"><section class="glass"><h2>Stream engine</h2><p>Velocity, impossible travel, card testing and shared-device rules on every transaction.</p></section><section class="glass"><h2>Anomaly model</h2><p>An Isolation Forest flags unusual amounts and timing alongside the rules.</p></section><section class="glass"><h2>AI investigator</h2><p>Retrieves policy notes, drafts a report and waits for a human decision.</p></section></div>'),
 "/dashboard": ("Dashboard", "Live fraud alert dashboard | Fraud Stream Engine",
  "Run five synthetic attack scenarios and investigate the alerts they raise.",
  "Live alert dashboard",
  '<p>Inject an attack, then tap an alert. <a href="/how-it-works">How scoring works</a>.</p><noscript>This dashboard needs JavaScript.</noscript><div class="row"><div>Events<b class="n" id="events">0</b></div><div>Alerts<b class="n" id="alerts">0</b></div><div>High-risk amount<b class="n" id="blocked">0</b></div></div><section class="glass"><h2>Attack simulator</h2><div id="sim"></div><p id="status" aria-live="polite"></p></section><div class="grid"><section class="glass"><h2>Risk timeline</h2><canvas class="chart" id="risk" aria-label="Risk score of recent alerts"></canvas></section><section class="glass"><h2>Top triggered rules</h2><canvas class="chart" id="rules" aria-label="Most frequent rules"></canvas></section></div><div class="grid"><section class="glass"><h2>Live alerts</h2><div id="feed"></div></section><section class="glass"><h2>AI copilot</h2><div id="chat" aria-live="polite"></div><input id="q" maxlength="300" placeholder="How should I handle card testing?" aria-label="Question"><button id="send">Ask</button></section></div><dialog id="drawer"><div id="report"></div><p><button id="close">Close</button></p></dialog><dialog id="keybox"><form method="dialog"><label for="key">API key</label><input id="key" type="password" autocomplete="off"><button>Unlock</button></form></dialog><script src="/static/app.js" defer></script>'),
 "/how-it-works": ("How it works", "How transactions are scored | Fraud Stream Engine",
  "Rules, anomaly detection, an optional 1D-CNN and AI-drafted reports with human approval.",
  "How a transaction is scored",
  '<img src="/static/flow.svg" width="320" height="300" alt="Flow: a transaction arrives, is scored by rules and anomaly detection, AI drafts a report, then an analyst decides"><p>Rules check velocity, travel distance, card testing and shared devices. An Isolation Forest flags unusual amounts and timing. The AI only drafts; a person decides. <a href="/dashboard">Try it on the dashboard</a>.</p>'),
 "/about": ("About", "About the project and its author | Fraud Stream Engine",
  "Fraud Stream Engine is a portfolio project by Nikhil Chary Sriramoju, using synthetic data only.",
  "About this project",
  '<p>Built by Nikhil Chary Sriramoju, a computer science student. All data is synthetic.</p><p><a href="https://github.com/Nikhil-creat">GitHub profile</a> and <a href="/how-it-works">how it works</a>.</p>'),
}

def render(path, label, title, desc, h1, body, status=200):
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
<link rel="stylesheet" href="/static/style.css"></head><body><canvas id="net" aria-hidden="true"></canvas><script src="/static/fx.js" defer></script><header><a href="/"><strong>Fraud Stream Engine</strong></a><nav aria-label="Main">{nav}</nav></header>
<main>{crumbs}<h1>{h1}</h1>{body}</main><footer>Built by Nikhil Chary Sriramoju. Synthetic data only.</footer></body></html>''', status)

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
