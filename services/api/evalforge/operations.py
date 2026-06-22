from __future__ import annotations

import random
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .adapters import get_adapter
from .evaluators import classify_failure, exact_match, example_to_dict, rubric_auto_score
from .jsonutil import dumps, loads
from .schemas import (
    DatasetCreate,
    DatasetRead,
    DatasetVersionCreate,
    DatasetVersionRead,
    EvaluationExampleCreate,
    EvaluationExampleRead,
    ExperimentCreate,
    ExperimentRead,
    ModelOutputRead,
    PairwiseLabelCreate,
    PairwiseLabelRead,
    PairwiseTask,
    RubricCreate,
    RubricRead,
    RubricScoreCreate,
)
from .storage import artifact_store
from .telemetry import EVALUATION_COUNT, EVALUATION_LATENCY, LABEL_COUNT


def _slug_path(slug: str, version: int) -> str:
    return f"datasets/{slug}/v{version}/examples.jsonl"


def _example_model(version_id: int, payload: EvaluationExampleCreate) -> models.EvaluationExample:
    return models.EvaluationExample(
        dataset_version_id=version_id,
        external_id=payload.external_id,
        prompt=payload.prompt,
        expected=payload.expected,
        category=payload.category,
        metadata_json=dumps(payload.metadata),
        is_quality_control=payload.is_quality_control,
        gold_preference=payload.gold_preference,
    )


def serialize_example(example: models.EvaluationExample) -> EvaluationExampleRead:
    return EvaluationExampleRead(
        id=example.id,
        external_id=example.external_id,
        prompt=example.prompt,
        expected=example.expected,
        category=example.category,
        metadata=loads(example.metadata_json),
        is_quality_control=example.is_quality_control,
        gold_preference=example.gold_preference,
    )


def serialize_dataset_version(version: models.DatasetVersion) -> DatasetVersionRead:
    return DatasetVersionRead(
        id=version.id,
        dataset_id=version.dataset_id,
        version=version.version,
        artifact_uri=version.artifact_uri,
        example_count=version.example_count,
        created_by=version.created_by,
        created_at=version.created_at,
    )


def serialize_dataset(dataset: models.Dataset) -> DatasetRead:
    return DatasetRead(
        id=dataset.id,
        slug=dataset.slug,
        name=dataset.name,
        description=dataset.description,
        current_version=dataset.current_version,
        created_at=dataset.created_at,
        versions=[serialize_dataset_version(version) for version in dataset.versions],
    )


def create_dataset(db: Session, payload: DatasetCreate) -> DatasetRead:
    existing = db.scalar(select(models.Dataset).where(models.Dataset.slug == payload.slug))
    if existing:
        raise ValueError(f"Dataset slug already exists: {payload.slug}")

    artifact_uri = artifact_store.write_jsonl(
        _slug_path(payload.slug, 1),
        [example.model_dump() for example in payload.examples],
    )
    dataset = models.Dataset(
        slug=payload.slug,
        name=payload.name,
        description=payload.description,
        current_version=1,
    )
    db.add(dataset)
    db.flush()

    version = models.DatasetVersion(
        dataset_id=dataset.id,
        version=1,
        artifact_uri=artifact_uri,
        example_count=len(payload.examples),
        created_by=payload.created_by,
    )
    db.add(version)
    db.flush()
    for example in payload.examples:
        db.add(_example_model(version.id, example))
    db.commit()
    db.refresh(dataset)
    return serialize_dataset(dataset)


def add_dataset_version(db: Session, dataset_id: int, payload: DatasetVersionCreate) -> DatasetVersionRead:
    dataset = db.get(models.Dataset, dataset_id)
    if not dataset:
        raise LookupError("Dataset not found")
    next_version = dataset.current_version + 1
    artifact_uri = artifact_store.write_jsonl(
        _slug_path(dataset.slug, next_version),
        [example.model_dump() for example in payload.examples],
    )
    version = models.DatasetVersion(
        dataset_id=dataset.id,
        version=next_version,
        artifact_uri=artifact_uri,
        example_count=len(payload.examples),
        created_by=payload.created_by,
    )
    db.add(version)
    db.flush()
    for example in payload.examples:
        db.add(_example_model(version.id, example))
    dataset.current_version = next_version
    db.commit()
    db.refresh(version)
    return serialize_dataset_version(version)


def create_rubric(db: Session, payload: RubricCreate) -> RubricRead:
    rubric = models.Rubric(
        name=payload.name,
        criteria_json=dumps([criterion.model_dump() for criterion in payload.criteria]),
    )
    db.add(rubric)
    db.commit()
    db.refresh(rubric)
    return serialize_rubric(rubric)


def serialize_rubric(rubric: models.Rubric) -> RubricRead:
    return RubricRead(
        id=rubric.id,
        name=rubric.name,
        criteria=loads(rubric.criteria_json, []),
        created_at=rubric.created_at,
    )


def create_experiment(db: Session, payload: ExperimentCreate) -> ExperimentRead:
    dataset_version = db.get(models.DatasetVersion, payload.dataset_version_id)
    if not dataset_version:
        raise LookupError("Dataset version not found")
    if payload.rubric_id and not db.get(models.Rubric, payload.rubric_id):
        raise LookupError("Rubric not found")
    experiment = models.Experiment(
        name=payload.name,
        dataset_version_id=payload.dataset_version_id,
        prompt_template=payload.prompt_template,
        models_json=dumps(payload.models),
        rubric_id=payload.rubric_id,
    )
    db.add(experiment)
    db.commit()
    db.refresh(experiment)
    return serialize_experiment(experiment)


def serialize_experiment(experiment: models.Experiment) -> ExperimentRead:
    return ExperimentRead(
        id=experiment.id,
        name=experiment.name,
        dataset_version_id=experiment.dataset_version_id,
        prompt_template=experiment.prompt_template,
        models=loads(experiment.models_json, []),
        rubric_id=experiment.rubric_id,
        status=experiment.status,
        created_at=experiment.created_at,
        completed_at=experiment.completed_at,
    )


def serialize_output(output: models.ModelOutput) -> ModelOutputRead:
    return ModelOutputRead(
        id=output.id,
        experiment_id=output.experiment_id,
        example_id=output.example_id,
        model_name=output.model_name,
        output_text=output.output_text,
        latency_ms=output.latency_ms,
        cost_usd=output.cost_usd,
        input_tokens=output.input_tokens,
        output_tokens=output.output_tokens,
        exact_match=output.exact_match,
        rubric_score=output.rubric_score,
        failure_category=output.failure_category,
        error=output.error,
    )


def run_experiment(db: Session, experiment_id: int, limit: int | None = None) -> ExperimentRead:
    experiment = db.get(models.Experiment, experiment_id)
    if not experiment:
        raise LookupError("Experiment not found")

    experiment.status = "running"
    db.commit()

    examples_query = (
        select(models.EvaluationExample)
        .where(models.EvaluationExample.dataset_version_id == experiment.dataset_version_id)
        .order_by(models.EvaluationExample.id)
    )
    if limit:
        examples_query = examples_query.limit(limit)
    examples = list(db.scalars(examples_query).all())
    model_names = loads(experiment.models_json, [])
    rubric = db.get(models.Rubric, experiment.rubric_id) if experiment.rubric_id else None
    criteria_count = len(loads(rubric.criteria_json, [])) if rubric else 0

    generated_rows: list[dict] = []
    for example in examples:
        formatted_prompt = experiment.prompt_template.format(
            prompt=example.prompt,
            expected=example.expected or "",
            category=example.category,
        )
        for model_name in model_names:
            adapter = get_adapter(model_name)
            response = adapter.generate(formatted_prompt, example.category)
            is_exact = exact_match(response.text, example.expected)
            failure_category = classify_failure(
                response.text,
                example.expected,
                example.category,
                response.error,
                is_exact,
            )
            output = models.ModelOutput(
                experiment_id=experiment.id,
                example_id=example.id,
                model_name=response.model_name,
                output_text=response.text,
                latency_ms=response.latency_ms,
                cost_usd=response.cost_usd,
                input_tokens=response.input_tokens,
                output_tokens=response.output_tokens,
                exact_match=is_exact,
                rubric_score=rubric_auto_score(response.text, example.expected, criteria_count)
                if rubric
                else None,
                failure_category=failure_category,
                error=response.error,
            )
            db.add(output)
            db.flush()
            status = "error" if response.error else "ok"
            EVALUATION_COUNT.labels(model_name=response.model_name, status=status).inc()
            EVALUATION_LATENCY.labels(model_name=response.model_name).observe(response.latency_ms)
            generated_rows.append(
                {
                    "output_id": output.id,
                    "experiment_id": experiment.id,
                    "example_id": example.id,
                    "model_name": response.model_name,
                    "output_text": response.text,
                    "latency_ms": response.latency_ms,
                    "cost_usd": response.cost_usd,
                    "exact_match": is_exact,
                    "failure_category": failure_category,
                }
            )

    artifact_store.write_parquet(f"experiments/{experiment.id}/outputs.parquet", generated_rows)
    experiment.status = "completed"
    experiment.completed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(experiment)
    return serialize_experiment(experiment)


def get_pairwise_task(
    db: Session, experiment_id: int, annotator_email: str | None = None
) -> PairwiseTask | None:
    experiment = db.get(models.Experiment, experiment_id)
    if not experiment:
        raise LookupError("Experiment not found")

    examples = list(
        db.scalars(
            select(models.EvaluationExample)
            .where(models.EvaluationExample.dataset_version_id == experiment.dataset_version_id)
            .order_by(models.EvaluationExample.id)
        ).all()
    )
    for example in examples:
        outputs = list(
            db.scalars(
                select(models.ModelOutput)
                .where(
                    models.ModelOutput.experiment_id == experiment.id,
                    models.ModelOutput.example_id == example.id,
                )
                .order_by(models.ModelOutput.id)
            ).all()
        )
        if len(outputs) < 2:
            continue
        if annotator_email:
            existing = db.scalar(
                select(models.PairwiseLabel).where(
                    models.PairwiseLabel.experiment_id == experiment.id,
                    models.PairwiseLabel.example_id == example.id,
                    models.PairwiseLabel.annotator_email == annotator_email,
                )
            )
            if existing:
                continue
        left, right = outputs[:2]
        if random.random() < 0.5:
            left, right = right, left
        return PairwiseTask(
            experiment_id=experiment.id,
            example_id=example.id,
            prompt=example.prompt,
            left_output_id=left.id,
            right_output_id=right.id,
            left_text=left.output_text,
            right_text=right.output_text,
            category=example.category,
            is_quality_control=example.is_quality_control,
        )
    return None


def create_pairwise_label(db: Session, payload: PairwiseLabelCreate) -> PairwiseLabelRead:
    example = db.get(models.EvaluationExample, payload.example_id)
    if not example:
        raise LookupError("Example not found")
    left = db.get(models.ModelOutput, payload.left_output_id)
    right = db.get(models.ModelOutput, payload.right_output_id)
    if not left or not right:
        raise LookupError("Output not found")

    qc_passed = None
    if example.is_quality_control and example.gold_preference:
        ordered_outputs = list(
            db.scalars(
                select(models.ModelOutput)
                .where(
                    models.ModelOutput.experiment_id == payload.experiment_id,
                    models.ModelOutput.example_id == payload.example_id,
                )
                .order_by(models.ModelOutput.id)
            ).all()
        )
        if len(ordered_outputs) >= 2 and payload.preference in {"left", "right"}:
            gold_output_id = (
                ordered_outputs[0].id
                if example.gold_preference == "left"
                else ordered_outputs[1].id
            )
            selected_output_id = (
                payload.left_output_id if payload.preference == "left" else payload.right_output_id
            )
            qc_passed = selected_output_id == gold_output_id

    label = models.PairwiseLabel(
        experiment_id=payload.experiment_id,
        example_id=payload.example_id,
        annotator_email=payload.annotator_email,
        left_output_id=payload.left_output_id,
        right_output_id=payload.right_output_id,
        preference=payload.preference,
        confidence=payload.confidence,
        comment=payload.comment,
        is_quality_control=example.is_quality_control,
        qc_passed=qc_passed,
    )
    db.add(label)
    db.commit()
    db.refresh(label)
    LABEL_COUNT.labels(preference=label.preference).inc()
    return PairwiseLabelRead(
        id=label.id,
        preference=label.preference,
        confidence=label.confidence,
        qc_passed=label.qc_passed,
        created_at=label.created_at,
    )


def create_rubric_score(db: Session, payload: RubricScoreCreate) -> None:
    if not db.get(models.ModelOutput, payload.output_id):
        raise LookupError("Output not found")
    score = models.RubricScore(
        output_id=payload.output_id,
        annotator_email=payload.annotator_email,
        score=payload.score,
        criterion_scores_json=dumps(payload.criterion_scores),
        confidence=payload.confidence,
        comment=payload.comment,
    )
    db.add(score)
    db.commit()


def export_dataset_rows(db: Session, dataset_version_id: int) -> list[dict]:
    examples = db.scalars(
        select(models.EvaluationExample)
        .where(models.EvaluationExample.dataset_version_id == dataset_version_id)
        .order_by(models.EvaluationExample.id)
    ).all()
    return [example_to_dict(example) for example in examples]
