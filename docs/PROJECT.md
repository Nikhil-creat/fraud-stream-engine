# Major project: real-time fraud and order risk platform
## Problem
Small shops lose money when cash-on-delivery orders are refused or fake. (Validate with shop interviews.)
## Modules
Stream scoring, rules, Isolation Forest, optional 1D-CNN, LLM investigator, shop accounts, order risk API.
## Stack
FastAPI, SQLite, Docker, Caddy (HTTPS), AWS EC2, GitHub Actions.
## Evaluation (to do)
Collect delivered/returned outcomes, then report precision and recall. No accuracy is claimed yet.
## Limitations
Order scoring is rule-based, single server, synthetic data for the fraud stream, privacy text not legally reviewed.
