"""Structural checks on single outputs: what counts as valid, invalid, unparseable or failed."""

import json

from conftest import envelope, make_output

from metadata_qa.validate import INVALID, REQUEST_FAILED, UNPARSEABLE, VALID, check_output


def test_valid_output(schemas, taxonomy):
    result = check_output(envelope(make_output()), schemas["output"], taxonomy)
    assert result.status == VALID
    assert result.data["innovation_name"] == "HarvestLink SMS"


def test_null_and_empty_values_are_valid(schemas, taxonomy):
    # Silence in the source is expressed with null and [], and that is structurally valid.
    output = make_output(innovation_name=None, use_cases=[], countries_of_use=[], outcome_type="none",
                         evidence=[], needs_review=True, review_reason="No name and no description.")
    assert check_output(envelope(output), schemas["output"], taxonomy).status == VALID


def test_missing_key_is_invalid(schemas, taxonomy):
    output = make_output()
    del output["countries_of_use"]
    result = check_output(envelope(output), schemas["output"], taxonomy)
    assert result.status == INVALID
    assert any("countries_of_use" in reason for reason in result.reasons)


def test_review_flag_needs_reason_and_no_reason_without_flag(schemas, taxonomy):
    flagged_without_reason = make_output(needs_review=True, review_reason=None)
    reason_without_flag = make_output(needs_review=False, review_reason="unsure")
    for output in (flagged_without_reason, reason_without_flag):
        assert check_output(envelope(output), schemas["output"], taxonomy).status == INVALID


def test_more_than_three_labels_is_invalid(schemas, taxonomy):
    output = make_output(use_cases=["Insurance", "Credit and savings", "Digital payments", "Market linkage"])
    assert check_output(envelope(output), schemas["output"], taxonomy).status == INVALID


def test_unknown_label_is_invalid_and_named(schemas, taxonomy):
    output = make_output(use_cases=["Climate-smart agriculture"])
    result = check_output(envelope(output), schemas["output"], taxonomy)
    assert result.status == INVALID
    assert result.reasons == ["unknown use-case label: 'Climate-smart agriculture'"]


def test_area_label_is_structurally_valid(schemas, taxonomy):
    # An area name is a known label: the output is valid, and the semantic
    # check later counts it as too broad.
    output = make_output(use_cases=["Post-harvest and markets"])
    assert check_output(envelope(output), schemas["output"], taxonomy).status == VALID


def test_truncated_response_is_unparseable_and_kept(schemas, taxonomy):
    raw = json.dumps(make_output())[:80]
    result = check_output(envelope(None, raw=raw), schemas["output"], taxonomy)
    assert result.status == UNPARSEABLE
    assert result.raw_output == raw


def test_code_fence_is_not_repaired(schemas, taxonomy):
    raw = "```json\n" + json.dumps(make_output()) + "\n```"
    assert check_output(envelope(None, raw=raw), schemas["output"], taxonomy).status == UNPARSEABLE


def test_failed_request(schemas, taxonomy):
    result = check_output(envelope(None, status="error"), schemas["output"], taxonomy)
    assert result.status == REQUEST_FAILED
    assert "503" in result.reasons[0]


def test_record_id_mismatch_is_invalid(schemas, taxonomy):
    result = check_output(envelope(make_output(record_id="SYN-002")), schemas["output"], taxonomy)
    assert result.status == INVALID
