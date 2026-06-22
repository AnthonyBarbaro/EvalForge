# Architecture

```mermaid
flowchart TD
  Web[Next.js TypeScript dashboard] --> API[FastAPI REST API]
  API --> DB[(PostgreSQL / local SQLite)]
  API --> Jobs[Redis + Celery/RQ boundary\nlocal in-process runner]
  API --> Artifacts[S3-compatible artifact store\nlocal JSONL + Parquet]
  Jobs --> Claude[Claude adapter]
  Jobs --> OSS[Open-source model adapter]
  API --> Reward[Preference model trainer\nTF-IDF logistic regression\nPyTorch/HF extension point]
  API --> Metrics[Prometheus metrics\nOpenTelemetry-ready middleware]
  Web --> Labels[Blind pairwise review\nrubrics, confidence, comments]
  Labels --> DB
  Reward --> Artifacts
```

## Data Flow

1. Researchers upload JSONL evaluation examples.
2. EvalForge writes the raw versioned artifact and normalizes examples into relational tables.
3. Experiments bind a dataset version, prompt template, model list, and optional rubric.
4. The evaluation engine generates outputs, tracks latency, token estimates, cost, exact-match status, rubric score, and failure taxonomy.
5. Annotators review randomized blind A/B tasks, assign preference, confidence, and comments.
6. Dashboard metrics aggregate win rate, exact-match accuracy, latency, cost, agreement, and failure categories.
7. Reward training converts pairwise labels into winner/loser samples and trains the TF-IDF baseline.
8. CI regression checks enforce failure, latency, cost, and win-rate thresholds.

## Production Boundaries

- Replace SQLite with PostgreSQL by setting `DATABASE_URL`.
- Replace local artifact paths with S3-compatible storage behind `ArtifactStore`.
- Run evaluation jobs through Celery/RQ workers when `REDIS_URL` is configured.
- Enable live model calls with `ENABLE_EXTERNAL_MODELS=true` and `ANTHROPIC_API_KEY`.
- Scrape `/metrics` with Prometheus.

