# Test Plan

The test plan avoids fabricated benchmark claims. Performance-related values should be recorded only from actual runs.

## Unit Tests

### API

- Dataset schema validation:
  - Required prompt fields
  - Metadata preservation
  - Future tags and expected properties
- Model adapters:
  - Claude fallback when external models are disabled
  - Open-source adapter interface compatibility
  - Token and cost accounting
  - Timeout and retry behavior after implementation
- Evaluators:
  - Exact-match normalization
  - Failure taxonomy
  - Rubric auto-score behavior
  - Percentile calculations
- Metrics:
  - Empty database metrics
  - Win-rate aggregation
  - Annotator agreement
  - Failure-rate and total-cost calculations after fields are added
- Reward model:
  - Pairwise label to winner/loser sample extraction
  - Insufficient data path
  - Validation metric reporting when both classes are present
- Regression gates:
  - Passing thresholds
  - Failure-rate failure
  - Latency failure
  - Cost failure
  - Win-rate failure

### Web

- Formatting helpers
- Dashboard metric rendering
- Dataset JSONL parsing
- API error display states
- Labeling controls and disabled states

## Integration Tests

- Create dataset, add version, list examples.
- Create rubric and experiment.
- Run an evaluation synchronously for deterministic smoke tests.
- Enqueue an asynchronous evaluation and poll job status.
- Store model outputs with version metadata after schema update.
- Fetch blind pairwise task and submit label.
- Verify QC label behavior with randomized output order.
- Train reward baseline from collected labels.
- List individual failures.
- Export experiment results as JSON and CSV after export endpoints are added.
- Run CI regression gate from configured thresholds.
- Run migrations against a clean PostgreSQL container after Alembic is added.

## End-To-End Tests

Use Playwright against the Docker Compose environment.

1. Upload a JSONL dataset.
2. Verify the dataset version appears in the Datasets tab.
3. Create an experiment from the newest dataset version.
4. Start an asynchronous run.
5. Poll until the run is completed.
6. Load a blind A/B labeling task.
7. Submit preference, confidence, and comment.
8. Inspect a failure row.
9. Export results as JSON and CSV after export support is added.
10. Run the CI gate and assert pass/fail display matches API output.

## CI Requirements

- API lint: `ruff check services/api/evalforge tests/api`
- API tests: `python -m pytest tests/api`
- Web tests: `pnpm --filter @evalforge/web test`
- Web build: `pnpm --filter @evalforge/web build`
- Regression gate: `python -m evalforge.cli regression --config ci-regression.yml` after seed data exists.

## Manual Verification

- Start API and web locally.
- Confirm `GET /health` returns `{"status":"ok"}`.
- Confirm dashboard loads live API data.
- Confirm no API keys are committed.
- Confirm `.env.example` documents required runtime variables.

