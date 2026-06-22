from __future__ import annotations

import uuid
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from . import models
from .config import get_settings
from .database import SessionLocal
from .operations import run_experiment

LOCAL_EXECUTOR = ThreadPoolExecutor(max_workers=2, thread_name_prefix="evalforge-job")
LOCAL_JOBS: dict[str, "JobStatus"] = {}


@dataclass
class JobStatus:
    id: str
    experiment_id: int
    status: str
    backend: str
    created_at: datetime
    updated_at: datetime
    error: str | None = None


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _set_experiment_status(db: Session, experiment_id: int, status: str) -> models.Experiment:
    experiment = db.get(models.Experiment, experiment_id)
    if not experiment:
        raise LookupError("Experiment not found")
    experiment.status = status
    db.commit()
    db.refresh(experiment)
    return experiment


def run_experiment_job(experiment_id: int, limit: int | None = None, job_id: str | None = None) -> None:
    if job_id and job_id in LOCAL_JOBS:
        LOCAL_JOBS[job_id].status = "running"
        LOCAL_JOBS[job_id].updated_at = _now()

    try:
        with SessionLocal() as db:
            run_experiment(db, experiment_id, limit)
    except Exception as exc:
        with SessionLocal() as db:
            experiment = db.get(models.Experiment, experiment_id)
            if experiment:
                experiment.status = "failed"
                db.commit()
        if job_id and job_id in LOCAL_JOBS:
            LOCAL_JOBS[job_id].status = "failed"
            LOCAL_JOBS[job_id].error = str(exc)
            LOCAL_JOBS[job_id].updated_at = _now()
        raise
    else:
        if job_id and job_id in LOCAL_JOBS:
            LOCAL_JOBS[job_id].status = "completed"
            LOCAL_JOBS[job_id].updated_at = _now()


def _enqueue_local(experiment_id: int, limit: int | None) -> JobStatus:
    job_id = f"local-{uuid.uuid4()}"
    status = JobStatus(
        id=job_id,
        experiment_id=experiment_id,
        status="queued",
        backend="local-thread",
        created_at=_now(),
        updated_at=_now(),
    )
    LOCAL_JOBS[job_id] = status
    future: Future[None] = LOCAL_EXECUTOR.submit(run_experiment_job, experiment_id, limit, job_id)

    def mark_failure(done: Future[None]) -> None:
        if done.exception() and job_id in LOCAL_JOBS:
            LOCAL_JOBS[job_id].status = "failed"
            LOCAL_JOBS[job_id].error = str(done.exception())
            LOCAL_JOBS[job_id].updated_at = _now()

    future.add_done_callback(mark_failure)
    return status


def _enqueue_redis(experiment_id: int, limit: int | None, redis_url: str) -> JobStatus:
    from redis import Redis
    from rq import Queue

    redis = Redis.from_url(redis_url)
    queue = Queue("evalforge", connection=redis)
    job = queue.enqueue(
        run_experiment_job,
        experiment_id,
        limit,
        job_timeout="2h",
        result_ttl=86400,
        failure_ttl=86400,
    )
    job.meta["experiment_id"] = experiment_id
    job.save_meta()
    return JobStatus(
        id=job.id,
        experiment_id=experiment_id,
        status="queued",
        backend="redis-rq",
        created_at=_now(),
        updated_at=_now(),
    )


def enqueue_experiment_run(experiment_id: int, limit: int | None = None) -> JobStatus:
    settings = get_settings()
    with SessionLocal() as db:
        _set_experiment_status(db, experiment_id, "queued")

    if settings.redis_url:
        return _enqueue_redis(experiment_id, limit, settings.redis_url)
    return _enqueue_local(experiment_id, limit)


def get_local_job(job_id: str) -> JobStatus | None:
    return LOCAL_JOBS.get(job_id)


def get_job_status(job_id: str) -> JobStatus | None:
    local = get_local_job(job_id)
    if local:
        return local

    settings = get_settings()
    if not settings.redis_url:
        return None

    from redis import Redis
    from rq.job import Job

    redis = Redis.from_url(settings.redis_url)
    try:
        job = Job.fetch(job_id, connection=redis)
    except Exception:
        return None

    started_at = job.started_at or job.created_at or _now()
    updated_at = job.ended_at or job.last_heartbeat or job.created_at or _now()
    status = job.get_status(refresh=True)
    status_text = status.value if hasattr(status, "value") else str(status)
    return JobStatus(
        id=job.id,
        experiment_id=int(job.meta.get("experiment_id", 0)),
        status=status_text,
        backend="redis-rq",
        created_at=started_at,
        updated_at=updated_at,
        error=str(job.exc_info) if job.exc_info else None,
    )
