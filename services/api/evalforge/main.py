from __future__ import annotations

import json
from contextlib import asynccontextmanager
from collections.abc import Callable
from typing import Annotated, Any

from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from . import models
from .database import get_db, init_db
from .evaluators import dashboard_metrics
from .jobs import enqueue_experiment_run, get_job_status
from .operations import (
    add_dataset_version,
    create_dataset,
    create_experiment,
    create_pairwise_label,
    create_rubric,
    create_rubric_score,
    export_dataset_rows,
    get_pairwise_task,
    run_experiment,
    serialize_dataset,
    serialize_dataset_version,
    serialize_experiment,
    serialize_output,
    serialize_rubric,
)
from .regression import evaluate_regression
from .reward import train_preference_baseline
from .schemas import (
    DashboardMetrics,
    DatasetCreate,
    DatasetRead,
    DatasetVersionCreate,
    DatasetVersionRead,
    EvaluationExampleCreate,
    EvaluationExampleRead,
    ExperimentCreate,
    EvaluationJobRead,
    ExperimentRead,
    ExperimentRunRequest,
    FailureRead,
    ModelOutputRead,
    PairwiseLabelCreate,
    PairwiseLabelRead,
    PairwiseTask,
    RegressionResult,
    RewardTrainingRequest,
    RewardTrainingResult,
    RubricCreate,
    RubricRead,
    RubricScoreCreate,
    UserCreate,
    UserRead,
)
from .telemetry import REQUEST_COUNT, prometheus_payload

@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="EvalForge API",
    version="0.1.0",
    description="Human feedback and LLM evaluation platform API",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        REQUEST_COUNT.labels(
            method=request.method,
            path=request.url.path,
            status=str(response.status_code),
        ).inc()
        return response


app.add_middleware(MetricsMiddleware)


def require_role(*allowed: str):
    def dependency(x_evalforge_role: Annotated[str, Header()] = "admin") -> str:
        if x_evalforge_role not in allowed:
            raise HTTPException(status_code=403, detail=f"Requires one of: {', '.join(allowed)}")
        return x_evalforge_role

    return dependency


def _http_error(exc: Exception) -> HTTPException:
    if isinstance(exc, LookupError):
        return HTTPException(status_code=404, detail=str(exc))
    if isinstance(exc, ValueError):
        return HTTPException(status_code=409, detail=str(exc))
    return HTTPException(status_code=400, detail=str(exc))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/metrics")
def metrics() -> Response:
    return Response(content=prometheus_payload(), media_type="text/plain; version=0.0.4")


@app.post(
    "/users",
    response_model=UserRead,
    dependencies=[Depends(require_role("admin"))],
)
def create_user(payload: UserCreate, db: Session = Depends(get_db)) -> models.User:
    user = models.User(email=payload.email, role=payload.role)
    db.add(user)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise _http_error(exc) from exc
    db.refresh(user)
    return user


@app.get("/users", response_model=list[UserRead])
def list_users(db: Session = Depends(get_db)) -> list[models.User]:
    return list(db.scalars(select(models.User).order_by(models.User.id)).all())


@app.post(
    "/datasets",
    response_model=DatasetRead,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
def post_dataset(payload: DatasetCreate, db: Session = Depends(get_db)) -> DatasetRead:
    try:
        return create_dataset(db, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.post(
    "/datasets/upload",
    response_model=DatasetRead,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
async def upload_dataset(
    slug: str,
    name: str,
    description: str = "",
    created_by: str = "system",
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
) -> DatasetRead:
    raw = (await file.read()).decode("utf-8")
    examples = []
    for line_number, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            examples.append(EvaluationExampleCreate(**json.loads(line)))
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid JSONL line {line_number}: {exc}") from exc
    return post_dataset(
        DatasetCreate(
            slug=slug,
            name=name,
            description=description,
            created_by=created_by,
            examples=examples,
        ),
        db,
    )


@app.get("/datasets", response_model=list[DatasetRead])
def list_datasets(db: Session = Depends(get_db)) -> list[DatasetRead]:
    datasets = list(db.scalars(select(models.Dataset).order_by(models.Dataset.id)).all())
    return [serialize_dataset(dataset) for dataset in datasets]


@app.get("/datasets/{dataset_id}", response_model=DatasetRead)
def get_dataset(dataset_id: int, db: Session = Depends(get_db)) -> DatasetRead:
    dataset = db.get(models.Dataset, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return serialize_dataset(dataset)


@app.post(
    "/datasets/{dataset_id}/versions",
    response_model=DatasetVersionRead,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
def post_dataset_version(
    dataset_id: int, payload: DatasetVersionCreate, db: Session = Depends(get_db)
) -> DatasetVersionRead:
    try:
        return add_dataset_version(db, dataset_id, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.get("/dataset-versions/{version_id}", response_model=DatasetVersionRead)
def get_dataset_version(version_id: int, db: Session = Depends(get_db)) -> DatasetVersionRead:
    version = db.get(models.DatasetVersion, version_id)
    if not version:
        raise HTTPException(status_code=404, detail="Dataset version not found")
    return serialize_dataset_version(version)


@app.get("/dataset-versions/{version_id}/examples", response_model=list[EvaluationExampleRead])
def list_examples(version_id: int, db: Session = Depends(get_db)) -> list[EvaluationExampleRead]:
    rows = export_dataset_rows(db, version_id)
    examples = list(
        db.scalars(
            select(models.EvaluationExample)
            .where(models.EvaluationExample.dataset_version_id == version_id)
            .order_by(models.EvaluationExample.id)
        ).all()
    )
    if not rows and not examples:
        raise HTTPException(status_code=404, detail="Dataset version not found or empty")
    from .operations import serialize_example

    return [serialize_example(example) for example in examples]


@app.post(
    "/rubrics",
    response_model=RubricRead,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
def post_rubric(payload: RubricCreate, db: Session = Depends(get_db)) -> RubricRead:
    try:
        return create_rubric(db, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.get("/rubrics", response_model=list[RubricRead])
def list_rubrics(db: Session = Depends(get_db)) -> list[RubricRead]:
    rubrics = list(db.scalars(select(models.Rubric).order_by(models.Rubric.id)).all())
    return [serialize_rubric(rubric) for rubric in rubrics]


@app.post(
    "/experiments",
    response_model=ExperimentRead,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
def post_experiment(payload: ExperimentCreate, db: Session = Depends(get_db)) -> ExperimentRead:
    try:
        return create_experiment(db, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.get("/experiments", response_model=list[ExperimentRead])
def list_experiments(db: Session = Depends(get_db)) -> list[ExperimentRead]:
    experiments = list(db.scalars(select(models.Experiment).order_by(models.Experiment.id)).all())
    return [serialize_experiment(experiment) for experiment in experiments]


@app.post(
    "/experiments/{experiment_id}/run",
    response_model=ExperimentRead,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
def post_run_experiment(
    experiment_id: int,
    payload: ExperimentRunRequest | None = None,
    db: Session = Depends(get_db),
) -> ExperimentRead:
    payload = payload or ExperimentRunRequest()
    if payload.asynchronous:
        try:
            job = enqueue_experiment_run(experiment_id, payload.limit)
            experiment = db.get(models.Experiment, experiment_id)
            if not experiment:
                raise LookupError("Experiment not found")
            return serialize_experiment(experiment).model_copy(
                update={"job_id": job.id, "job_backend": job.backend}
            )
        except Exception as exc:
            raise _http_error(exc) from exc
    try:
        return run_experiment(db, experiment_id, payload.limit)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.get("/jobs/{job_id}", response_model=EvaluationJobRead)
def get_job(job_id: str) -> EvaluationJobRead:
    status = get_job_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
    return EvaluationJobRead(
        id=status.id,
        experiment_id=status.experiment_id,
        status=status.status,
        backend=status.backend,
        created_at=status.created_at,
        updated_at=status.updated_at,
        error=status.error,
    )


@app.get("/experiments/{experiment_id}/outputs", response_model=list[ModelOutputRead])
def list_outputs(experiment_id: int, db: Session = Depends(get_db)) -> list[ModelOutputRead]:
    outputs = list(
        db.scalars(
            select(models.ModelOutput)
            .where(models.ModelOutput.experiment_id == experiment_id)
            .order_by(models.ModelOutput.id)
        ).all()
    )
    return [serialize_output(output) for output in outputs]


@app.get("/labels/task", response_model=PairwiseTask | None)
def label_task(
    experiment_id: int,
    annotator_email: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> PairwiseTask | None:
    try:
        return get_pairwise_task(db, experiment_id, annotator_email)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.post(
    "/labels/pairwise",
    response_model=PairwiseLabelRead,
    dependencies=[Depends(require_role("admin", "researcher", "annotator"))],
)
def post_pairwise_label(
    payload: PairwiseLabelCreate, db: Session = Depends(get_db)
) -> PairwiseLabelRead:
    try:
        return create_pairwise_label(db, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@app.post(
    "/rubric-scores",
    status_code=204,
    dependencies=[Depends(require_role("admin", "researcher", "annotator"))],
)
def post_rubric_score(payload: RubricScoreCreate, db: Session = Depends(get_db)) -> Response:
    try:
        create_rubric_score(db, payload)
    except Exception as exc:
        raise _http_error(exc) from exc
    return Response(status_code=204)


@app.get("/dashboard/metrics", response_model=DashboardMetrics)
def get_dashboard_metrics(db: Session = Depends(get_db)) -> DashboardMetrics:
    return dashboard_metrics(db)


@app.get("/failures", response_model=list[FailureRead])
def list_failures(
    experiment_id: int | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[FailureRead]:
    query = select(models.ModelOutput).where(models.ModelOutput.failure_category.is_not(None))
    if experiment_id:
        query = query.where(models.ModelOutput.experiment_id == experiment_id)
    outputs = list(db.scalars(query.order_by(models.ModelOutput.id.desc()).limit(limit)).all())
    failures: list[FailureRead] = []
    for output in outputs:
        example = db.get(models.EvaluationExample, output.example_id)
        if not example:
            continue
        failures.append(
            FailureRead(
                output_id=output.id,
                experiment_id=output.experiment_id,
                model_name=output.model_name,
                prompt=example.prompt,
                output_text=output.output_text,
                expected=example.expected,
                category=example.category,
                failure_category=output.failure_category,
                latency_ms=output.latency_ms,
                cost_usd=output.cost_usd,
            )
        )
    return failures


@app.post(
    "/reward-model/train",
    response_model=RewardTrainingResult,
    dependencies=[Depends(require_role("admin", "researcher"))],
)
def post_train_reward_model(
    payload: RewardTrainingRequest, db: Session = Depends(get_db)
) -> RewardTrainingResult:
    return train_preference_baseline(
        db,
        experiment_id=payload.experiment_id,
        min_confidence=payload.min_confidence,
    )


@app.post("/ci/regression", response_model=RegressionResult)
def post_regression(
    thresholds: dict[str, Any] | None = None, db: Session = Depends(get_db)
) -> RegressionResult:
    return evaluate_regression(db, thresholds)
