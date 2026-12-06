"""Structural checks for records, reference annotations and outputs.

Records and annotations must be right before anything is scored, so problems
there raise DataError. Model outputs are allowed to be wrong: each one gets a
status and a list of reasons, and the raw text is kept.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from jsonschema import Draft202012Validator

from . import DataError
from .io import index_by_id
from .taxonomy import Taxonomy

# Output statuses, in the order a response can fail.
REQUEST_FAILED = "request_failed"  # no response at all
UNPARSEABLE = "unparseable"  # response is not a JSON object
INVALID = "invalid"  # JSON, but breaks the schema or uses unknown labels
VALID = "valid"


def normalise(text: str) -> str:
    """Case- and whitespace-insensitive form used for all string comparisons."""
    return re.sub(r"\s+", " ", text).strip().casefold()


def _schema_errors(validator: Draft202012Validator, instance: object) -> list[str]:
    messages = []
    for error in sorted(validator.iter_errors(instance), key=lambda e: list(e.absolute_path)):
        where = "/".join(str(part) for part in error.absolute_path) or "(top level)"
        messages.append(f"{where}: {error.message}")
    return messages


def check_records(rows: list[dict], schema: dict) -> dict[str, dict]:
    validator = Draft202012Validator(schema)
    for row in rows:
        errors = _schema_errors(validator, row)
        if errors:
            raise DataError(f"record {row.get('record_id', '?')} is invalid: " + "; ".join(errors))
    return index_by_id(rows, "records")


def check_reference(
    rows: list[dict], schema: dict, records: dict[str, dict], taxonomy: Taxonomy
) -> dict[str, dict]:
    validator = Draft202012Validator(schema)
    for row in rows:
        errors = _schema_errors(validator, row)
        if errors:
            raise DataError(f"reference {row.get('record_id', '?')} is invalid: " + "; ".join(errors))
    reference = index_by_id(rows, "reference")
    if set(reference) != set(records):
        missing = sorted(set(records) - set(reference))
        extra = sorted(set(reference) - set(records))
        raise DataError(f"reference and records do not match: missing {missing}, extra {extra}")

    narrow = taxonomy.narrow_labels
    for record_id, ref in reference.items():
        source = normalise(records[record_id]["source_text"])
        uc = ref["use_cases"]
        for label in uc["required_any"] + uc["acceptable"]:
            if label not in narrow:
                raise DataError(f"reference {record_id}: '{label}' is not a narrow label in the taxonomy")
        if not set(uc["required_any"]) <= set(uc["acceptable"]):
            raise DataError(f"reference {record_id}: required_any must be part of acceptable")
        if uc["expect_empty"] and (uc["required_any"] or uc["acceptable"]):
            raise DataError(f"reference {record_id}: expect_empty cannot list labels")
        if not uc["expect_empty"] and not uc["required_any"]:
            raise DataError(f"reference {record_id}: required_any is empty but expect_empty is false")
        # Every annotated name and country must actually occur in the source text;
        # otherwise the annotation itself would be unsupported.
        for name in ref["innovation_name"]:
            if normalise(name) not in source:
                raise DataError(f"reference {record_id}: name '{name}' does not occur in the source text")
        use = {normalise(c) for c in ref["countries_of_use"]}
        other = {normalise(c) for c in ref["countries_other_roles"]}
        if use & other:
            raise DataError(f"reference {record_id}: a country is listed both as a place of use and in another role")
        for country in ref["countries_of_use"] + ref["countries_other_roles"]:
            if normalise(country) not in source:
                raise DataError(f"reference {record_id}: country '{country}' does not occur in the source text")
    return reference


@dataclass
class OutputCheck:
    record_id: str
    status: str
    reasons: list[str] = field(default_factory=list)
    data: dict | None = None  # parsed output, only when status is VALID
    raw_output: str | None = None


def check_envelopes(
    rows: list[dict], schema: dict, records: dict[str, dict], prompt_version: str, run_type: str
) -> dict[str, dict]:
    validator = Draft202012Validator(schema)
    for row in rows:
        errors = _schema_errors(validator, row)
        if errors:
            raise DataError(f"output envelope {row.get('record_id', '?')} is invalid: " + "; ".join(errors))
    envelopes = index_by_id(rows, f"outputs for {prompt_version}")
    if set(envelopes) != set(records):
        missing = sorted(set(records) - set(envelopes))
        extra = sorted(set(envelopes) - set(records))
        raise DataError(
            f"outputs for {prompt_version} do not cover the record set: missing {missing}, extra {extra}"
        )
    for record_id, row in envelopes.items():
        if row["prompt_version"] != prompt_version:
            raise DataError(
                f"{record_id}: output says prompt_version '{row['prompt_version']}', config says '{prompt_version}'"
            )
        # Fixtures and real model responses are never mixed in one evaluation.
        if row["source"] != run_type:
            raise DataError(f"{record_id}: output source '{row['source']}' does not match run type '{run_type}'")
    return envelopes


def check_output(envelope: dict, schema: dict, taxonomy: Taxonomy) -> OutputCheck:
    record_id = envelope["record_id"]
    raw = envelope["raw_output"]
    if envelope["status"] != "ok":
        return OutputCheck(record_id, REQUEST_FAILED, [envelope.get("error", "request failed")], raw_output=raw)
    # No repair: code fences, trailing text or a cut-off response all count as unparseable.
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        return OutputCheck(record_id, UNPARSEABLE, [f"not valid JSON: {exc.msg} at char {exc.pos}"], raw_output=raw)
    if not isinstance(parsed, dict):
        return OutputCheck(record_id, UNPARSEABLE, ["JSON is not an object"], raw_output=raw)

    reasons = _schema_errors(Draft202012Validator(schema), parsed)
    if parsed.get("record_id") != record_id:
        reasons.append(f"record_id in output is {parsed.get('record_id')!r}, expected {record_id!r}")
    for label in parsed.get("use_cases") or []:
        if isinstance(label, str) and not taxonomy.is_known(label):
            reasons.append(f"unknown use-case label: '{label}'")
    if reasons:
        return OutputCheck(record_id, INVALID, reasons, raw_output=raw)
    return OutputCheck(record_id, VALID, [], data=parsed, raw_output=raw)
