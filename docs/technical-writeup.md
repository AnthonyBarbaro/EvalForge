# Technical Write-Up

EvalForge is organized as a monorepo with a Next.js dashboard and FastAPI backend. The backend is the source of truth for dataset versions, experiments, generated outputs, human labels, rubric scores, and reward-model training records.

## Key Decisions

- Dataset uploads are immutable versions. Each upload writes a raw JSONL artifact and normalized rows.
- Experiment runs always reference a dataset version, so prompt regressions are reproducible.
- Model adapters share one interface. Local deterministic adapters keep development and CI stable; Claude calls are enabled only by environment.
- Human feedback is blind and randomized at task load time. Quality-control labels are evaluated against stable output IDs so ordering randomization does not invalidate checks.
- Metrics are derived from stored observations: generated outputs, labels, costs, and latencies.
- The first reward model is intentionally simple: TF-IDF features plus logistic regression. This makes calibration and error analysis cheap before moving to a transformer.

## API Surface

- `POST /datasets`, `POST /datasets/upload`, `POST /datasets/{id}/versions`
- `POST /experiments`, `POST /experiments/{id}/run`
- `GET /labels/task`, `POST /labels/pairwise`
- `POST /rubrics`, `POST /rubric-scores`
- `GET /dashboard/metrics`, `GET /failures`
- `POST /reward-model/train`
- `POST /ci/regression`
- `GET /metrics`

## Reward Model

Pairwise preferences are transformed into binary samples:

- winner: `label=1`
- loser: `label=0`

The baseline reports:

- validation accuracy
- ROC-AUC when the validation split contains both classes
- expected calibration error
- validation misses for error analysis

The PyTorch/Hugging Face extension point should reuse the same sample extraction code and replace only the trainer.

## CI/CD Evaluation

`make regression` loads `ci-regression.yml` and fails the process if measured metrics exceed thresholds. This is suitable for pull-request gates after a seed or staging evaluation run.

## What Is Measured

EvalForge measures:

- number of evaluation examples
- evaluation throughput from completed outputs over job runtime
- median and p95 model latency
- cost per 1,000 examples
- human-label agreement
- preference-model accuracy, ROC-AUC, calibration
- failure categories
- regression-test runtime from CI logs

The repository does not claim production performance metrics. Generate local metrics with:

```bash
make seed
make regression
```

