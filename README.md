# Fraud Stream Engine (v1)
FastAPI, rule engine, optional 1D-CNN (ONNX), keyword RAG, LLM investigator, live dashboard.

Run: `cp .env.example .env && docker compose up --build`, open http://localhost:8000
Test: `python -m pytest`

v2 adds Redpanda (Kafka API), PostgreSQL, Redis dedup, Isolation Forest, Prometheus, Grafana, API key and analyst feedback.
Demo stream: `docker compose exec app python -m scripts.producer`
Not built: Flink, Qdrant, Next.js. Velocity windows are in memory.
Public demo has no authentication: each visitor can trigger LLM calls on your key.
