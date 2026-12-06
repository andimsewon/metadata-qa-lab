"""Load a run configuration, evaluate every listed run on the same records, and collect provenance."""

from __future__ import annotations

import platform
from dataclasses import dataclass
from datetime import datetime, timezone
from importlib.metadata import version as package_version
from pathlib import Path

from . import DataError, __version__
from .evaluate import assess_record, assessments_to_dicts, compute_metrics
from .io import load_json, load_jsonl, load_schema, require_file, sha256_file
from .taxonomy import load_taxonomy
from .validate import check_envelopes, check_output, check_records, check_reference

RUN_TYPES = {
    "fixture": "Illustrative fixture evaluation",
    "model": "Model run evaluation",
}
REQUIRED_KEYS = ("run_type", "root", "schemas", "records", "reference", "taxonomy", "split", "annotation_status", "runs", "output_dir", "report_name")


@dataclass
class Config:
    path: Path
    root: Path
    data: dict

    def resolve(self, relative: str) -> Path:
        return (self.root / relative).resolve()

    def display(self, relative: str) -> str:
        return relative.replace("\\", "/")


def load_config(path: Path) -> Config:
    data = load_json(path, "configuration")
    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise DataError(f"configuration {path} is missing: {', '.join(missing)}")
    if data["run_type"] not in RUN_TYPES:
        raise DataError(f"run_type must be one of {sorted(RUN_TYPES)}, got {data['run_type']!r}")
    # A model run cannot be reported without the model and its settings.
    if data["run_type"] == "model" and not isinstance(data.get("model"), dict):
        raise DataError("a model run needs a 'model' object with at least an 'id' and the generation settings")
    if data["run_type"] == "model" and "id" not in data["model"]:
        raise DataError("the 'model' object needs an 'id'")
    runs = data["runs"]
    if not isinstance(runs, list) or not runs:
        raise DataError("configuration needs at least one run")
    names = [run.get("name") for run in runs]
    if len(set(names)) != len(names) or not all(names):
        raise DataError("every run needs a unique name")
    for run in runs:
        for key in ("prompt", "outputs"):
            if key not in run:
                raise DataError(f"run {run['name']} is missing '{key}'")
    root = (path.parent / data["root"]).resolve()
    return Config(path=path.resolve(), root=root, data=data)


def run_comparison(config: Config) -> dict:
    cfg = config.data
    schema_dir = config.resolve(cfg["schemas"])
    record_schema = load_schema("record.schema.json", schema_dir)
    reference_schema = load_schema("reference.schema.json", schema_dir)
    envelope_schema = load_schema("run_output.schema.json", schema_dir)
    output_schema = load_schema("output.schema.json", schema_dir)

    records_path = config.resolve(cfg["records"])
    reference_path = config.resolve(cfg["reference"])
    taxonomy_path = config.resolve(cfg["taxonomy"])

    taxonomy = load_taxonomy(taxonomy_path)
    records = check_records(load_jsonl(records_path, "records"), record_schema)
    reference = check_reference(load_jsonl(reference_path, "reference"), reference_schema, records, taxonomy)

    runs = {}
    run_provenance = []
    for run in cfg["runs"]:
        prompt_path = require_file(config.resolve(run["prompt"]), f"prompt for {run['name']}")
        outputs_path = config.resolve(run["outputs"])
        envelopes = check_envelopes(
            load_jsonl(outputs_path, f"outputs for {run['name']}"),
            envelope_schema, records, run["name"], cfg["run_type"],
        )
        assessments = []
        for record_id in sorted(records):
            check = check_output(envelopes[record_id], output_schema, taxonomy)
            assessments.append(assess_record(check, reference[record_id], records[record_id]["source_text"], taxonomy))
        result = compute_metrics(assessments, reference)
        result["records"] = assessments_to_dicts(assessments)
        runs[run["name"]] = result
        run_provenance.append({
            "name": run["name"],
            "prompt": config.display(run["prompt"]),
            "prompt_sha256": sha256_file(prompt_path),
            "outputs": config.display(run["outputs"]),
            "outputs_sha256": sha256_file(outputs_path),
        })

    now = datetime.now(timezone.utc)
    inputs_digest = sha256_file(records_path)[:8]
    provenance = {
        "run_id": f"{cfg['run_type']}-{now.strftime('%Y%m%dT%H%M%SZ')}-{inputs_digest}",
        "date_utc": now.isoformat(timespec="seconds"),
        "run_type": cfg["run_type"],
        "run_type_label": RUN_TYPES[cfg["run_type"]],
        "config": config.path.relative_to(config.root).as_posix() if config.path.is_relative_to(config.root) else str(config.path),
        "records": {"path": cfg["records"], "sha256": sha256_file(records_path), "count": len(records), "split": cfg["split"]},
        "reference": {"path": cfg["reference"], "sha256": sha256_file(reference_path), "annotation_status": cfg["annotation_status"]},
        "taxonomy": {"path": cfg["taxonomy"], "version": taxonomy.version, "sha256": sha256_file(taxonomy_path)},
        "runs": run_provenance,
        "model": cfg.get("model") if cfg["run_type"] == "model" else "not applicable (fixture outputs)",
        "evaluator_version": __version__,
        "python": platform.python_version(),
        "jsonschema": package_version("jsonschema"),
    }
    return {"provenance": provenance, "runs": runs}
