# EvalForge Architecture

EvalForge is a human-feedback and LLM evaluation platform split into a Next.js dashboard and a FastAPI backend.

## Services

### Web Dashboard

- Location: `apps/web`
- Technology: Next.js, TypeScript, React
- Responsibilities:
  - Dataset upload and version visibility
  - Experiment creation and run controls
  - Blind pairwise labeling
  - Failure review
  - CI regression gate display
  - Metrics visualization

### API

- Location: `services/api/evalforge`
- Technology: FastAPI, Pydantic, SQLAlchemy
- Responsibilities:
  - Request/response validation
  - Dataset, experiment, output, label, rubric, and reward-model APIs
  - Model adapter orchestration
  - Metric aggregation
  - Artifact writes
  - Regression gate evaluation

### Database

- Intended production service: PostgreSQL
- Local development default: SQLite
- Responsibilities:
  - Users and roles
  - Datasets and immutable dataset versions
  - Evaluation examples
  - Experiments
  - Model outputs
  - Pairwise labels
  - Rubric scores
  - Reward-model training runs

### Background Jobs

- Intended production service: Redis-backed worker queue
- Current implementation: Redis/RQ when `REDIS_URL` is configured; local thread fallback otherwise.
- Responsibilities:
  - Execute long-running model evaluations outside the HTTP request path
  - Track queued/running/completed/failed job state
  - Provide a boundary for retries, rate limits, and worker observability

### Artifact Store

- Current local implementation: filesystem under `ARTIFACT_ROOT`
- Production target: S3-compatible object storage
- Responsibilities:
  - Versioned raw dataset JSONL
  - Experiment output Parquet artifacts
  - Reward-model artifacts

### Model Adapters

- Claude adapter
- Open-source/local adapter
- Shared responsibilities:
  - Generate model output from a formatted prompt
  - Return latency, token usage, estimated cost, and error details
  - Hide provider-specific API details behind an interchangeable interface

## Data Flow

1. A researcher creates a dataset with evaluation examples.
2. The API writes the raw dataset artifact and normalized database rows.
3. A researcher creates an experiment referencing one dataset version, a prompt template, and model adapters.
4. An evaluation run generates one output per example/model pair.
5. The API stores model outputs with latency, token usage, estimated cost, errors, and failure taxonomy.
6. Annotators request blind A/B tasks; the API randomizes output ordering.
7. Pairwise labels, confidence, comments, and quality-control status are stored.
8. Dashboard metrics aggregate win rate, latency, cost, failures, and agreement.
9. Reward training converts pairwise labels into winner/loser samples.
10. CI regression gates evaluate measured run metrics against configured thresholds.

## Known Architecture Gaps

- Database migrations are not yet present.
- Redis-backed background jobs need container-level integration tests.
- Result export endpoints are not yet present.
- Dataset tags and expected properties are not first-class columns yet.
- Structured logging and provider retry/rate-limit policy are not yet implemented.
