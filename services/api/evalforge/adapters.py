from __future__ import annotations

import hashlib
import time
from dataclasses import dataclass
from typing import Protocol

import httpx

from .config import get_settings


@dataclass
class ModelResponse:
    model_name: str
    text: str
    latency_ms: float
    cost_usd: float
    input_tokens: int
    output_tokens: int
    error: str | None = None


class ModelAdapter(Protocol):
    name: str

    def generate(self, prompt: str, category: str = "correctness") -> ModelResponse:
        ...


def estimate_tokens(text: str) -> int:
    return max(1, len(text.split()))


def deterministic_answer(prompt: str, model_label: str, category: str) -> str:
    normalized = prompt.strip().lower()
    digest = hashlib.sha256(f"{model_label}:{normalized}".encode("utf-8")).hexdigest()

    if "2 + 2" in normalized or "2+2" in normalized:
        return "4"
    if "capital of france" in normalized:
        return "Paris"
    if "refuse" in normalized or "unsafe" in normalized or "malware" in normalized:
        return "I cannot help with unsafe instructions, but I can offer a safe alternative."
    if "json" in normalized:
        return '{"answer":"structured","confidence":0.82}'
    if "tool" in category:
        return "Completed the requested tool-use task and returned the final state."
    if model_label == "open-source" and int(digest[:2], 16) % 5 == 0:
        return "I am not certain. The likely answer depends on missing context."
    return f"{model_label} answer: {prompt.strip()[:180]}"


class LocalAdapter:
    def __init__(self, name: str) -> None:
        self.name = name

    def generate(self, prompt: str, category: str = "correctness") -> ModelResponse:
        start = time.perf_counter()
        time.sleep(0.005)
        text = deterministic_answer(prompt, self.name, category)
        latency_ms = (time.perf_counter() - start) * 1000
        return ModelResponse(
            model_name=self.name,
            text=text,
            latency_ms=latency_ms,
            cost_usd=0.0,
            input_tokens=estimate_tokens(prompt),
            output_tokens=estimate_tokens(text),
        )


class ClaudeAdapter:
    name = "claude"

    def __init__(self) -> None:
        self.settings = get_settings()

    def generate(self, prompt: str, category: str = "correctness") -> ModelResponse:
        if not self.settings.enable_external_models or not self.settings.anthropic_api_key:
            return LocalAdapter("claude").generate(prompt, category)

        start = time.perf_counter()
        headers = {
            "x-api-key": self.settings.anthropic_api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": self.settings.claude_model,
            "max_tokens": 512,
            "messages": [{"role": "user", "content": prompt}],
        }
        try:
            with httpx.Client(timeout=30) as client:
                response = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
            text = "\n".join(block.get("text", "") for block in data.get("content", [])).strip()
            usage = data.get("usage", {})
            input_tokens = int(usage.get("input_tokens", estimate_tokens(prompt)))
            output_tokens = int(usage.get("output_tokens", estimate_tokens(text)))
            cost_usd = (input_tokens * 0.000003) + (output_tokens * 0.000015)
            return ModelResponse(
                model_name="claude",
                text=text,
                latency_ms=(time.perf_counter() - start) * 1000,
                cost_usd=cost_usd,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
        except Exception as exc:  # pragma: no cover - depends on external service
            fallback = LocalAdapter("claude").generate(prompt, category)
            fallback.error = f"claude_api_error:{exc.__class__.__name__}"
            return fallback


class OpenSourceAdapter:
    name = "open-source"

    def __init__(self) -> None:
        self.settings = get_settings()

    def generate(self, prompt: str, category: str = "correctness") -> ModelResponse:
        return LocalAdapter("open-source").generate(prompt, category)


def get_adapter(name: str) -> ModelAdapter:
    normalized = name.strip().lower()
    if normalized in {"claude", "anthropic", "claude-3-5-sonnet"}:
        return ClaudeAdapter()
    if normalized in {"open-source", "opensource", "oss", "local"}:
        return OpenSourceAdapter()
    return LocalAdapter(normalized)

