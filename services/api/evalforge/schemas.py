from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


Role = Literal["admin", "researcher", "annotator", "viewer"]
Preference = Literal["left", "right", "tie", "invalid"]


class UserCreate(BaseModel):
    email: str
    role: Role = "annotator"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: str
    created_at: datetime


class EvaluationExampleCreate(BaseModel):
    external_id: str
    prompt: str
    expected: str | None = None
    category: str = "correctness"
    metadata: dict[str, Any] = Field(default_factory=dict)
    is_quality_control: bool = False
    gold_preference: Preference | None = None


class EvaluationExampleRead(BaseModel):
    id: int
    external_id: str
    prompt: str
    expected: str | None
    category: str
    metadata: dict[str, Any]
    is_quality_control: bool
    gold_preference: str | None


class DatasetCreate(BaseModel):
    slug: str
    name: str
    description: str = ""
    created_by: str = "system"
    examples: list[EvaluationExampleCreate]


class DatasetVersionCreate(BaseModel):
    created_by: str = "system"
    examples: list[EvaluationExampleCreate]


class DatasetVersionRead(BaseModel):
    id: int
    dataset_id: int
    version: int
    artifact_uri: str
    example_count: int
    created_by: str
    created_at: datetime


class DatasetRead(BaseModel):
    id: int
    slug: str
    name: str
    description: str
    current_version: int
    created_at: datetime
    versions: list[DatasetVersionRead] = Field(default_factory=list)


class RubricCriterion(BaseModel):
    name: str
    description: str
    weight: float = 1.0
    max_score: float = 5.0


class RubricCreate(BaseModel):
    name: str
    criteria: list[RubricCriterion]


class RubricRead(BaseModel):
    id: int
    name: str
    criteria: list[RubricCriterion]
    created_at: datetime


class ExperimentCreate(BaseModel):
    name: str
    dataset_version_id: int
    prompt_template: str = "{prompt}"
    models: list[str] = Field(default_factory=lambda: ["claude", "open-source"])
    rubric_id: int | None = None


class ExperimentRead(BaseModel):
    id: int
    name: str
    dataset_version_id: int
    prompt_template: str
    models: list[str]
    rubric_id: int | None
    status: str
    created_at: datetime
    completed_at: datetime | None
    job_id: str | None = None
    job_backend: str | None = None


class ExperimentRunRequest(BaseModel):
    limit: int | None = None
    asynchronous: bool = False


class EvaluationJobRead(BaseModel):
    id: str
    experiment_id: int
    status: str
    backend: str
    created_at: datetime
    updated_at: datetime
    error: str | None = None


class ModelOutputRead(BaseModel):
    id: int
    experiment_id: int
    example_id: int
    model_name: str
    output_text: str
    latency_ms: float
    cost_usd: float
    input_tokens: int
    output_tokens: int
    exact_match: bool
    rubric_score: float | None
    failure_category: str | None
    error: str | None


class PairwiseTask(BaseModel):
    experiment_id: int
    example_id: int
    prompt: str
    left_output_id: int
    right_output_id: int
    left_text: str
    right_text: str
    category: str
    is_quality_control: bool


class PairwiseLabelCreate(BaseModel):
    experiment_id: int
    example_id: int
    annotator_email: str
    left_output_id: int
    right_output_id: int
    preference: Preference
    confidence: int = Field(default=3, ge=1, le=5)
    comment: str = ""


class PairwiseLabelRead(BaseModel):
    id: int
    preference: str
    confidence: int
    qc_passed: bool | None
    created_at: datetime


class RubricScoreCreate(BaseModel):
    output_id: int
    annotator_email: str
    score: float = Field(ge=0)
    criterion_scores: dict[str, float] = Field(default_factory=dict)
    confidence: int = Field(default=3, ge=1, le=5)
    comment: str = ""


class DashboardMetrics(BaseModel):
    datasets: int
    examples: int
    experiments: int
    labels: int
    outputs: int
    win_rate: dict[str, float]
    exact_match_accuracy: dict[str, float]
    median_latency_ms: float
    p95_latency_ms: float
    cost_per_1000_examples: float
    human_label_agreement: float | None
    failure_categories: dict[str, int]


class FailureRead(BaseModel):
    output_id: int
    experiment_id: int
    model_name: str
    prompt: str
    output_text: str
    expected: str | None
    category: str
    failure_category: str | None
    latency_ms: float
    cost_usd: float


class RewardTrainingRequest(BaseModel):
    experiment_id: int | None = None
    min_confidence: int = Field(default=1, ge=1, le=5)


class RewardTrainingResult(BaseModel):
    run_id: int
    model_type: str
    training_examples: int
    validation_accuracy: float | None
    roc_auc: float | None
    calibration_error: float | None
    artifact_uri: str
    metrics: dict[str, Any]


class RegressionResult(BaseModel):
    passed: bool
    checked_at: datetime
    thresholds: dict[str, Any]
    metrics: DashboardMetrics
    failures: list[str]
