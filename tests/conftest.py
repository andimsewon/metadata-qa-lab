import json
from pathlib import Path

import pytest

from metadata_qa.io import load_schema
from metadata_qa.taxonomy import load_taxonomy

REPO = Path(__file__).resolve().parents[1]
SCHEMAS = REPO / "schemas"


@pytest.fixture(scope="session")
def taxonomy():
    return load_taxonomy(REPO / "data/synthetic/demo_taxonomy.json")


@pytest.fixture(scope="session")
def schemas():
    return {
        name: load_schema(f"{name}.schema.json", SCHEMAS)
        for name in ("record", "reference", "output", "run_output")
    }


def make_output(record_id="SYN-001", **overrides):
    """A valid output; override fields to break it."""
    output = {
        "record_id": record_id,
        "innovation_name": "HarvestLink SMS",
        "use_cases": ["Price and market information"],
        "countries_of_use": ["Malawi", "Zambia"],
        "outcome_type": "claimed",
        "evidence": [{"field": "countries_of_use", "value": "Malawi", "quote": "Members in Malawi and Zambia"}],
        "needs_review": False,
        "review_reason": None,
    }
    output.update(overrides)
    return output


def envelope(output, record_id="SYN-001", source="fixture", prompt_version="demo_v2", raw=None, status="ok"):
    row = {
        "record_id": record_id,
        "source": source,
        "prompt_version": prompt_version,
        "status": status,
        "raw_output": raw if raw is not None or status != "ok" else json.dumps(output),
    }
    if status != "ok":
        row["error"] = "HTTP 503: model overloaded"
    return row


def write_jsonl(path: Path, rows):
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return path
