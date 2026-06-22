# TODO

Ordered by dependency and importance.

## Completed In This Pass

- Added asynchronous experiment-run dispatch.
- Added Redis/RQ queue support when `REDIS_URL` is configured.
- Added local thread fallback for tests and single-process development.
- Added `GET /jobs/{job_id}`.
- Added a Docker Compose worker service.
- Added integration test coverage for the local async path.

## 1. Database Migrations

- Add Alembic configuration.
- Create an initial migration for the current schema.
- Update startup and Docker entrypoints so production uses migrations rather than `create_all`.

## 2. Result Metadata Completeness

- Add explicit `dataset_version_id`, `prompt_version`, and `model_version` to output rows.
- Store the prompt template version on experiments.
- Include these fields in result artifacts and response schemas.

## 3. Export Results

- Add JSON and CSV export endpoints for experiment outputs and failures.
- Add frontend export buttons.
- Include result metadata, labels, rubric scores, and failure categories.

## 4. Dataset Example Schema

- Promote `expected_properties` and `tags` to first-class fields.
- Backfill seed data.
- Preserve arbitrary metadata for source-specific fields.

## 5. Metrics Completeness

- Add explicit `failure_rate` and `total_cost_usd` fields to dashboard metrics.
- Keep cost-per-1,000 examples as a derived field.
- Add tests for empty and populated metric states.

## 6. Structured Logging

- Add JSON logs for HTTP requests, model calls, job lifecycle events, and failures.
- Include experiment ID, dataset version ID, model name, job ID, and request ID where available.

## 7. Retry, Timeout, and Rate Limits

- Add retry/backoff around external model providers.
- Add provider-specific rate limiting.
- Surface exhausted retries as structured model errors.

## 8. Test Coverage Expansion

- Add unit tests for graders, failure taxonomy, metrics, and reward sample extraction.
- Add Redis-backed worker integration tests and export endpoint tests.
- Add Playwright E2E tests for dataset upload, experiment run, labeling, failure review, and CI gate.

## 9. Deployment Deliverables

- Add production deployment notes.
- Publish a public GitHub repository.
- Deploy a live demo.
- Record the demo video using `docs/demo-video-script.md`.
