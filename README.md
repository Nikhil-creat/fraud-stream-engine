# Fraud Stream Engine (v1)
FastAPI, rule engine, optional 1D-CNN (ONNX), keyword RAG, LLM investigator, live dashboard.

Run: `cp .env.example .env && docker compose up --build`, open http://localhost:8000
Test: `python -m pytest`

Not yet built: Kafka, Flink, PostgreSQL, Redis, Qdrant, Next.js, Grafana, auth. State is in memory.
Public demo has no authentication: each visitor can trigger LLM calls on your key.
