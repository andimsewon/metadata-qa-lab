"""File loading with clear errors."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from . import DataError

SCHEMA_DIR = Path(__file__).resolve().parents[2] / "schemas"


def require_file(path: Path, what: str) -> Path:
    if not path.is_file():
        raise DataError(f"{what} not found: {path}")
    return path


def load_json(path: Path, what: str) -> Any:
    require_file(path, what)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DataError(f"{what} is not valid JSON ({path}): {exc}") from exc


def load_jsonl(path: Path, what: str) -> list[dict]:
    require_file(path, what)
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise DataError(f"{what}, line {number} is not valid JSON ({path}): {exc}") from exc
        if not isinstance(row, dict):
            raise DataError(f"{what}, line {number} is not a JSON object ({path})")
        rows.append(row)
    if not rows:
        raise DataError(f"{what} is empty: {path}")
    return rows


def index_by_id(rows: list[dict], what: str) -> dict[str, dict]:
    """Map record_id to row. Fails on a missing or repeated ID."""
    index: dict[str, dict] = {}
    for position, row in enumerate(rows, start=1):
        record_id = row.get("record_id")
        if not isinstance(record_id, str) or not record_id:
            raise DataError(f"{what}, row {position} has no record_id")
        if record_id in index:
            raise DataError(f"{what} has a duplicate record_id: {record_id}")
        index[record_id] = row
    return index


def load_schema(name: str, schema_dir: Path | None = None) -> dict:
    return load_json((schema_dir or SCHEMA_DIR) / name, f"schema {name}")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
