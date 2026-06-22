from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models
from .jsonutil import dumps
from .schemas import RewardTrainingResult
from .storage import artifact_store


@dataclass
class PreferenceSample:
    text: str
    label: int


def _sample_text(prompt: str, response: str) -> str:
    return f"Prompt:\n{prompt}\n\nResponse:\n{response}"


def collect_preference_samples(
    db: Session, experiment_id: int | None = None, min_confidence: int = 1
) -> list[PreferenceSample]:
    query = select(models.PairwiseLabel).where(
        models.PairwiseLabel.preference.in_(["left", "right"]),
        models.PairwiseLabel.confidence >= min_confidence,
    )
    if experiment_id:
        query = query.where(models.PairwiseLabel.experiment_id == experiment_id)
    labels = list(db.scalars(query).all())

    samples: list[PreferenceSample] = []
    for label in labels:
        example = db.get(models.EvaluationExample, label.example_id)
        left = db.get(models.ModelOutput, label.left_output_id)
        right = db.get(models.ModelOutput, label.right_output_id)
        if not example or not left or not right:
            continue
        if label.preference == "left":
            winner, loser = left, right
        else:
            winner, loser = right, left
        samples.append(PreferenceSample(_sample_text(example.prompt, winner.output_text), 1))
        samples.append(PreferenceSample(_sample_text(example.prompt, loser.output_text), 0))
    return samples


def expected_calibration_error(probabilities: list[float], labels: list[int], bins: int = 10) -> float:
    if not probabilities:
        return 0.0
    total = len(probabilities)
    ece = 0.0
    for index in range(bins):
        low = index / bins
        high = (index + 1) / bins
        bucket = [
            (probability, label)
            for probability, label in zip(probabilities, labels)
            if low <= probability < high or (index == bins - 1 and probability == 1.0)
        ]
        if not bucket:
            continue
        confidence = sum(probability for probability, _ in bucket) / len(bucket)
        accuracy = sum(label for _, label in bucket) / len(bucket)
        ece += (len(bucket) / total) * abs(confidence - accuracy)
    return ece


def train_preference_baseline(
    db: Session, experiment_id: int | None = None, min_confidence: int = 1
) -> RewardTrainingResult:
    samples = collect_preference_samples(db, experiment_id, min_confidence)
    artifact_dir = Path(artifact_store.root) / "reward_models"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    metrics: dict[str, Any] = {
        "model": "tfidf-logistic-regression",
        "notes": [],
        "error_analysis": [],
    }
    validation_accuracy: float | None = None
    roc_auc: float | None = None
    calibration_error: float | None = None
    artifact_uri = ""

    if len(samples) < 4 or len({sample.label for sample in samples}) < 2:
        metrics["notes"].append("Need at least four winner/loser samples with both classes.")
    else:
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            from sklearn.metrics import accuracy_score, roc_auc_score
            from sklearn.model_selection import train_test_split
            from sklearn.pipeline import Pipeline
        except ImportError:
            metrics["notes"].append("Install the ml extra to train: pip install -e '.[ml]'.")
        else:
            texts = [sample.text for sample in samples]
            labels = [sample.label for sample in samples]
            stratify = labels if min(labels.count(0), labels.count(1)) >= 2 else None
            x_train, x_val, y_train, y_val = train_test_split(
                texts,
                labels,
                test_size=0.35,
                random_state=42,
                stratify=stratify,
            )
            pipeline = Pipeline(
                [
                    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=8000)),
                    (
                        "classifier",
                        LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
                    ),
                ]
            )
            pipeline.fit(x_train, y_train)
            predictions = pipeline.predict(x_val)
            probabilities = [float(value) for value in pipeline.predict_proba(x_val)[:, 1]]
            validation_accuracy = float(accuracy_score(y_val, predictions))
            if len(set(y_val)) > 1:
                roc_auc = float(roc_auc_score(y_val, probabilities))
            calibration_error = expected_calibration_error(probabilities, y_val)
            missed = [
                {
                    "text": text[:500],
                    "label": label,
                    "prediction": int(prediction),
                    "probability": probability,
                }
                for text, label, prediction, probability in zip(
                    x_val, y_val, predictions, probabilities
                )
                if int(prediction) != int(label)
            ]
            metrics["error_analysis"] = missed[:20]
            artifact_uri = str(artifact_dir / "tfidf_logistic_regression.pkl")
            with open(artifact_uri, "wb") as handle:
                pickle.dump(pipeline, handle)

    run = models.RewardModelRun(
        model_type="tfidf-logistic-regression",
        training_examples=len(samples),
        validation_accuracy=validation_accuracy,
        roc_auc=roc_auc,
        calibration_error=calibration_error,
        metrics_json=dumps(metrics),
        artifact_uri=artifact_uri,
    )
    db.add(run)
    db.commit()
    db.refresh(run)

    return RewardTrainingResult(
        run_id=run.id,
        model_type=run.model_type,
        training_examples=run.training_examples,
        validation_accuracy=run.validation_accuracy,
        roc_auc=run.roc_auc,
        calibration_error=run.calibration_error,
        artifact_uri=run.artifact_uri,
        metrics=metrics,
    )
