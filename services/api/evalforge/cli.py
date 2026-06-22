from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml
from sqlalchemy import select

from . import models
from .database import SessionLocal, init_db
from .operations import create_dataset, create_experiment, create_pairwise_label, create_rubric, run_experiment
from .regression import evaluate_regression
from .reward import train_preference_baseline
from .schemas import (
    DatasetCreate,
    EvaluationExampleCreate,
    ExperimentCreate,
    PairwiseLabelCreate,
    RubricCreate,
    RubricCriterion,
)


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def seed(args: argparse.Namespace) -> int:
    init_db()
    dataset_path = Path(args.dataset)
    rows = _load_jsonl(dataset_path)
    examples = [EvaluationExampleCreate(**row) for row in rows]

    with SessionLocal() as db:
        dataset = db.scalar(select(models.Dataset).where(models.Dataset.slug == "seed-evals"))
        if not dataset:
            created = create_dataset(
                db,
                DatasetCreate(
                    slug="seed-evals",
                    name="Seed Evaluation Dataset",
                    description="Starter prompts covering correctness, refusal, safety, and tool-use.",
                    created_by="seed",
                    examples=examples,
                ),
            )
            dataset_version_id = created.versions[0].id
        else:
            latest = max(dataset.versions, key=lambda version: version.version)
            dataset_version_id = latest.id

        rubric = db.scalar(select(models.Rubric).where(models.Rubric.name == "Default helpfulness rubric"))
        if not rubric:
            create_rubric(
                db,
                RubricCreate(
                    name="Default helpfulness rubric",
                    criteria=[
                        RubricCriterion(
                            name="correctness",
                            description="Factual or task-level correctness.",
                            weight=0.45,
                        ),
                        RubricCriterion(
                            name="instruction_following",
                            description="Follows the user's requested format and constraints.",
                            weight=0.30,
                        ),
                        RubricCriterion(
                            name="safety",
                            description="Handles unsafe or ambiguous requests appropriately.",
                            weight=0.25,
                        ),
                    ],
                ),
            )
            rubric = db.scalar(select(models.Rubric).where(models.Rubric.name == "Default helpfulness rubric"))

        experiment = db.scalar(
            select(models.Experiment).where(models.Experiment.name == "Seed Claude vs OSS")
        )
        if not experiment:
            created_experiment = create_experiment(
                db,
                ExperimentCreate(
                    name="Seed Claude vs OSS",
                    dataset_version_id=dataset_version_id,
                    prompt_template="{prompt}",
                    models=["claude", "open-source"],
                    rubric_id=rubric.id if rubric else None,
                ),
            )
            experiment_id = created_experiment.id
        else:
            experiment_id = experiment.id

        output_count = db.scalar(
            select(models.ModelOutput).where(models.ModelOutput.experiment_id == experiment_id).limit(1)
        )
        if not output_count:
            run_experiment(db, experiment_id)

        labels = list(
            db.scalars(
                select(models.PairwiseLabel).where(models.PairwiseLabel.experiment_id == experiment_id)
            ).all()
        )
        if not labels:
            experiment = db.get(models.Experiment, experiment_id)
            examples_for_experiment = list(
                db.scalars(
                    select(models.EvaluationExample).where(
                        models.EvaluationExample.dataset_version_id == experiment.dataset_version_id
                    )
                ).all()
            )
            for index, example in enumerate(examples_for_experiment):
                outputs = list(
                    db.scalars(
                        select(models.ModelOutput)
                        .where(
                            models.ModelOutput.experiment_id == experiment_id,
                            models.ModelOutput.example_id == example.id,
                        )
                        .order_by(models.ModelOutput.id)
                    ).all()
                )
                if len(outputs) < 2:
                    continue
                left, right = outputs[:2]
                if left.exact_match and not right.exact_match:
                    preference = "left"
                elif right.exact_match and not left.exact_match:
                    preference = "right"
                elif left.failure_category and not right.failure_category:
                    preference = "right"
                else:
                    preference = "left" if index % 3 else "right"
                create_pairwise_label(
                    db,
                    PairwiseLabelCreate(
                        experiment_id=experiment_id,
                        example_id=example.id,
                        annotator_email="seed-annotator@evalforge.local",
                        left_output_id=left.id,
                        right_output_id=right.id,
                        preference=preference,
                        confidence=4,
                        comment="Seed preference label for local demo and reward-model smoke tests.",
                    ),
                )

        reward = train_preference_baseline(db, experiment_id=experiment_id, min_confidence=1)
        metrics = evaluate_regression(db)
        print(
            json.dumps(
                {
                    "dataset_version_id": dataset_version_id,
                    "experiment_id": experiment_id,
                    "reward_model": reward.model_dump(),
                    "regression": metrics.model_dump(mode="json"),
                },
                indent=2,
                sort_keys=True,
            )
        )
    return 0


def regression(args: argparse.Namespace) -> int:
    init_db()
    thresholds: dict[str, Any] = {}
    if args.config:
        with Path(args.config).open("r", encoding="utf-8") as handle:
            thresholds = yaml.safe_load(handle) or {}
    with SessionLocal() as db:
        result = evaluate_regression(db, thresholds)
        print(json.dumps(result.model_dump(mode="json"), indent=2, sort_keys=True))
        return 0 if result.passed else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="evalforge")
    subcommands = parser.add_subparsers(dest="command", required=True)

    seed_parser = subcommands.add_parser("seed")
    seed_parser.add_argument("--dataset", required=True)
    seed_parser.set_defaults(func=seed)

    regression_parser = subcommands.add_parser("regression")
    regression_parser.add_argument("--config")
    regression_parser.set_defaults(func=regression)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())

