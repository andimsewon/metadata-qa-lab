"""Records, references and output files must be consistent, or evaluation stops with a clear error."""

import copy

import pytest
from conftest import REPO, envelope, make_output

from metadata_qa import DataError
from metadata_qa.io import index_by_id, load_jsonl
from metadata_qa.validate import check_envelopes, check_records, check_reference

RECORDS = load_jsonl(REPO / "data/synthetic/records.jsonl", "records")
REFERENCE = load_jsonl(REPO / "data/synthetic/reference.jsonl", "reference")


@pytest.fixture
def records(schemas):
    return check_records(copy.deepcopy(RECORDS), schemas["record"])


def test_shipped_data_is_consistent(records, schemas, taxonomy):
    reference = check_reference(copy.deepcopy(REFERENCE), schemas["reference"], records, taxonomy)
    assert len(records) == len(reference) == 16


def test_duplicate_record_id(schemas):
    rows = copy.deepcopy(RECORDS) + [copy.deepcopy(RECORDS[0])]
    with pytest.raises(DataError, match="duplicate record_id: SYN-001"):
        check_records(rows, schemas["record"])


def test_missing_record_id():
    with pytest.raises(DataError, match="has no record_id"):
        index_by_id([{"source_text": "x"}], "records")


def test_reference_missing_a_record(records, schemas, taxonomy):
    with pytest.raises(DataError, match="missing \\['SYN-016'\\]"):
        check_reference(copy.deepcopy(REFERENCE[:-1]), schemas["reference"], records, taxonomy)


def reference_with(change):
    rows = copy.deepcopy(REFERENCE)
    change(rows[0])  # SYN-001
    return rows


@pytest.mark.parametrize(
    "change, message",
    [
        (lambda r: r.update(outcome_type="maybe"), "is invalid"),
        (lambda r: r["use_cases"].update(acceptable=["Price information"], required_any=[]), "not a narrow label"),
        (lambda r: r["use_cases"].update(acceptable=["Post-harvest and markets"]), "not a narrow label"),
        (lambda r: r["use_cases"].update(required_any=["Market linkage"]), "required_any must be part of acceptable"),
        (lambda r: r["use_cases"].update(expect_empty=True), "expect_empty cannot list labels"),
        (lambda r: r.update(countries_of_use=["Malawi", "Mozambique"]), "does not occur in the source"),
        (lambda r: r.update(countries_other_roles=["Malawi"]), "both as a place of use"),
        (lambda r: r.update(innovation_name=["Lowveld SMS"]), "does not occur in the source"),
    ],
)
def test_invalid_annotations_fail_clearly(records, schemas, taxonomy, change, message):
    with pytest.raises(DataError, match=message):
        check_reference(reference_with(change), schemas["reference"], records, taxonomy)


def all_envelopes(records, **kwargs):
    return [envelope(make_output(record_id=rid), record_id=rid, **kwargs) for rid in sorted(records)]


def test_outputs_must_cover_the_record_set(records, schemas):
    rows = all_envelopes(records)[:-1]
    with pytest.raises(DataError, match="do not cover the record set: missing \\['SYN-016'\\]"):
        check_envelopes(rows, schemas["run_output"], records, "demo_v2", "fixture")


def test_outputs_with_extra_record(records, schemas):
    rows = all_envelopes(records) + [envelope(make_output(record_id="SYN-099"), record_id="SYN-099")]
    with pytest.raises(DataError, match="extra \\['SYN-099'\\]"):
        check_envelopes(rows, schemas["run_output"], records, "demo_v2", "fixture")


def test_prompt_version_must_match_config(records, schemas):
    with pytest.raises(DataError, match="prompt_version 'demo_v2', config says 'demo_v1'"):
        check_envelopes(all_envelopes(records), schemas["run_output"], records, "demo_v1", "fixture")


def test_fixture_and_model_outputs_are_not_mixed(records, schemas):
    rows = all_envelopes(records)
    rows[3]["source"] = "model"
    with pytest.raises(DataError, match="does not match run type 'fixture'"):
        check_envelopes(rows, schemas["run_output"], records, "demo_v2", "fixture")


def test_failed_request_needs_error_text(records, schemas):
    rows = all_envelopes(records)
    rows[0] = {**rows[0], "status": "error", "raw_output": None}
    with pytest.raises(DataError, match="is invalid"):
        check_envelopes(rows, schemas["run_output"], records, "demo_v2", "fixture")
