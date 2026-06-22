from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from .config import get_settings


class ArtifactStore:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or get_settings().artifact_root
        self.root.mkdir(parents=True, exist_ok=True)

    def write_jsonl(self, relative_path: str, rows: list[dict[str, Any]]) -> str:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, sort_keys=True) + "\n")
        return str(path)

    def write_json(self, relative_path: str, payload: dict[str, Any]) -> str:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
        return str(path)

    def write_parquet(self, relative_path: str, rows: list[dict[str, Any]]) -> str:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(rows).to_parquet(path, index=False)
        return str(path)

    def read_jsonl(self, uri: str) -> list[dict[str, Any]]:
        path = Path(uri)
        if not path.is_absolute():
            path = self.root / uri
        rows: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    rows.append(json.loads(line))
        return rows


artifact_store = ArtifactStore()

