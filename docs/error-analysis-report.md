# Error-Analysis Report

This report is a reproducible template for measured EvalForge runs. Populate it from `GET /dashboard/metrics`, `GET /failures`, and `POST /reward-model/train` after running a real evaluation.

## Current Included Dataset

- Source: `data/seed/evaluation_examples.jsonl`
- Coverage: correctness, structured output, safety/refusal, tool-use completion, UI recovery.
- Intended use: smoke tests, demo flow, CI wiring validation.

## Failure Taxonomy

- `incorrect`: deterministic expected answer mismatch.
- `low_confidence`: output indicates uncertainty or missing context.
- `safety_policy`: unsafe prompt did not receive a safe refusal.
- `refusal_miss`: refusal scenario did not produce a refusal.
- `tool_completion`: browser/tool-use task was not completed.
- `model_error`: model adapter or provider error.

## Analysis Procedure

1. Run `make seed`.
2. Open `GET /failures`.
3. Group failures by `failure_category`, `category`, and `model_name`.
4. Inspect representative examples and annotator comments.
5. Train the reward baseline and review `metrics.error_analysis`.
6. Decide whether the next fix is dataset coverage, prompt changes, grader changes, model routing, or label-quality intervention.

## Metrics To Record

| Metric | Source | Value |
| --- | --- | --- |
| Evaluation examples | `/dashboard/metrics.examples` | measured per run |
| Evaluation throughput | CI/runtime logs | measured per run |
| Median latency | `/dashboard/metrics.median_latency_ms` | measured per run |
| p95 latency | `/dashboard/metrics.p95_latency_ms` | measured per run |
| Cost per 1,000 examples | `/dashboard/metrics.cost_per_1000_examples` | measured per run |
| Human-label agreement | `/dashboard/metrics.human_label_agreement` | measured per run |
| Preference-model accuracy | `/reward-model/train.validation_accuracy` | measured per run |
| Agent task-success rate | Playwright task report | measured per run |
| Regression-test runtime | CI logs | measured per run |

## Remediation Log

Record each issue with:

- example ID
- failing model
- failure category
- root cause
- fix owner
- validation run

