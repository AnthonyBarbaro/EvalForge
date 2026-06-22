# EvalForge

EvalForge is a production-style human feedback and LLM evaluation platform. It supports dataset versioning, prompt regression runs, blind pairwise review, rubric scoring, failure analysis, lightweight preference-model training, and CI/CD regression checks.

## Stack

- `apps/web`: Next.js and TypeScript dashboard.
- `services/api`: FastAPI REST API with SQLAlchemy persistence.
- PostgreSQL-ready schema with SQLite local defaults.
- Redis/RQ-backed job boundary with a local thread fallback.
- Local artifact storage with Parquet/JSONL-ready interfaces.
- Claude and open-source model adapters with deterministic local fallbacks.
- TF-IDF/logistic-regression preference baseline with hooks for PyTorch/Hugging Face.
- Prometheus metrics and OpenTelemetry-friendly request boundaries.

## Quick Start

```bash
make install
cp .env.example .env
make seed
make api
```

In another terminal:

```bash
make web
```

Open `http://localhost:3000`.

## Core Workflows

- Upload and version evaluation datasets via `POST /datasets`.
- Create experiments via `POST /experiments`.
- Run model comparisons with `POST /experiments/{id}/run`; pass `{"asynchronous": true}` to queue a background run.
- Inspect background run state with `GET /jobs/{job_id}`.
- Collect blind pairwise labels with `POST /labels/pairwise`.
- Score outputs against configurable rubrics with `POST /rubrics` and run output scoring.
- Train the preference baseline with `POST /reward-model/train`.
- Review failures with `GET /failures`.
- Run CI regression gates with `make regression`.

## Production Notes

Local development uses SQLite and in-process evaluation jobs. Production deployments should point `DATABASE_URL` at PostgreSQL, set `REDIS_URL`, route artifacts to S3-compatible storage, set `ENABLE_EXTERNAL_MODELS=true`, and provide `ANTHROPIC_API_KEY`.

See:

- [Architecture](docs/architecture.md)
- [Technical write-up](docs/technical-writeup.md)
- [Error analysis](docs/error-analysis-report.md)
- [Demo script](docs/demo-video-script.md)
