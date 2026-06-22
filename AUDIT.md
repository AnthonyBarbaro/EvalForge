# EvalForge Audit

Audit date: 2026-06-22

This audit reflects repository state after adding asynchronous evaluation dispatch. It does not claim benchmark or production performance results.

## Core Workflow

| Criterion | Status | Evidence | Gap |
| --- | --- | --- | --- |
| 1. A user can create a versioned evaluation dataset. | Complete | `POST /datasets`, `POST /datasets/{dataset_id}/versions`, `Dataset` and `DatasetVersion` models. | Needs migration-backed schema before production use. |
| 2. A dataset contains prompts, expected properties, tags, and metadata. | Partial | Examples store `prompt`, `expected`, `category`, and `metadata_json`. | No first-class `expected_properties` object or `tags` array; tags can only be embedded in metadata today. |
| 3. The system supports at least two interchangeable model adapters. | Complete | Claude and open-source adapters share `ModelAdapter` behavior with deterministic local fallback. | External open-source provider integration is still a stub. |
| 4. Evaluation runs execute asynchronously. | Complete | `POST /experiments/{id}/run` supports `{"asynchronous": true}`, queues work through Redis/RQ when `REDIS_URL` is configured, and uses a local thread fallback otherwise. `GET /jobs/{job_id}` exposes job status. | Needs broader Redis integration testing. |
| 5. Results store model outputs, latency, token usage, estimated cost, errors, model version, prompt version, and dataset version. | Partial | `ModelOutput` stores output text, latency, token usage, cost, errors, and experiment relationship. | Result rows do not explicitly store `model_version`, `prompt_version`, or `dataset_version_id`; these are inferred through experiment metadata. |
| 6. Users can perform blind pairwise A/B preference labeling. | Complete | `GET /labels/task` randomizes left/right output order; `POST /labels/pairwise` stores preference, confidence, comments, and QC status. | Needs stronger task assignment/locking for multiple annotators. |
| 7. The dashboard reports win rate, failure rate, latency percentiles, total cost, and annotator agreement. | Partial | Dashboard/API report win rate, failure categories, median/p95 latency, cost per 1,000 examples, and agreement. | API does not expose explicit `failure_rate` or `total_cost_usd` fields; cost is currently normalized per 1,000 examples. |
| 8. Users can inspect individual failures and export results as JSON or CSV. | Partial | `GET /failures` and dashboard failure table exist. | No JSON/CSV export endpoints for result sets yet. |

## Engineering Requirements

| Requirement | Status | Evidence | Gap |
| --- | --- | --- | --- |
| Python FastAPI backend | Complete | `services/api/evalforge/main.py`. | None for current scope. |
| Next.js/TypeScript frontend | Complete | `apps/web`. | None for current scope. |
| PostgreSQL persistence | Partial | SQLAlchemy schema and PostgreSQL URL in Docker Compose. | Local default is SQLite; no migrations or production DB initialization path beyond `create_all`. |
| Redis-backed background jobs | Partial | `services/api/evalforge/jobs.py` enqueues Redis/RQ jobs when `REDIS_URL` is set; Docker Compose includes a worker service. | Integration tests currently cover the local fallback, not a real Redis worker. |
| Docker Compose local environment | Partial | `docker-compose.yml` has web, API, worker, Postgres, and Redis. | Database migrations are still absent. |
| Pydantic request/response schemas | Complete | `services/api/evalforge/schemas.py`. | Some response schemas need fields added as result metadata expands. |
| Database migrations | Missing | No Alembic directory or migration revisions. | Add Alembic and stop relying on `Base.metadata.create_all` for production. |
| Structured logging | Missing | Default Uvicorn logging only. | Add JSON structured application logs with request/job context. |
| Retry, timeout, and rate-limit handling | Partial | Claude adapter uses an HTTP timeout. | No retry/backoff or rate limiter around model calls. |
| Unit and integration tests | Partial | API workflow test and frontend format test. | Coverage is thin; no queue, export, migrations, or E2E browser tests. |
| GitHub Actions CI | Complete | `.github/workflows/ci.yml`. | CI should add migrations and worker tests after implementation. |
| Seed/demo dataset | Complete | `data/seed/evaluation_examples.jsonl`. | Needs examples with explicit tags and expected properties after schema update. |
| No hard-coded API keys | Complete | `.env.example` uses empty `ANTHROPIC_API_KEY`; no real keys in code. | None observed. |
| `.env.example` | Complete | Root `.env.example` includes `DATABASE_URL`, `REDIS_URL`, artifact settings, and model-provider flags. | None observed. |
| Architecture documentation | Partial | `docs/architecture.md` exists. | Add root `ARCHITECTURE.md` requested by acceptance criteria. |
| Reproducible local setup | Partial | `Makefile`, README, Docker Compose. | Needs migrations, queue worker command, and export verification. |

## Highest-Priority Gap Addressed

The highest-priority missing item was asynchronous evaluation execution. This pass added queue dispatch, job status inspection, a Docker Compose worker, and integration test coverage for the local async path.

## Current Highest-Priority Remaining Gap

Database migrations are now the highest-priority remaining engineering gap because schema changes are already needed for first-class tags, expected properties, and explicit result version fields.
