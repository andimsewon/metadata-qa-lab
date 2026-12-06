"""Numerators and denominators on a small example that can be checked by hand."""

import pytest
from conftest import envelope, make_output

from metadata_qa.evaluate import Rate, assess_record, compute_metrics, use_cases_acceptable
from metadata_qa.report import format_difference, format_rate
from metadata_qa.validate import check_output

SOURCES = {
    "SYN-001": "HarvestLink SMS sends prices. Members in Malawi and Zambia receive the messages. Funded from Norway.",
    "SYN-002": "DripCheck is a soil moisture kit used in Kenya.",
    "SYN-003": "Husk to Char sells biochar in Cambodia.",
}


def ref(record_id, **overrides):
    base = {
        "record_id": record_id,
        "innovation_name": [],
        "use_cases": {"determinate": True, "expect_empty": False, "required_any": [], "acceptable": []},
        "countries_of_use": [],
        "countries_other_roles": [],
        "outcome_type": "none",
        "needs_review": False,
    }
    base.update(overrides)
    return base


REFERENCE = {
    "SYN-001": ref("SYN-001", innovation_name=["HarvestLink SMS"],
                   use_cases={"determinate": True, "expect_empty": False,
                              "required_any": ["Price and market information"],
                              "acceptable": ["Price and market information"]},
                   countries_of_use=["Malawi", "Zambia"], countries_other_roles=["Norway"], outcome_type="claimed"),
    "SYN-002": ref("SYN-002", innovation_name=["DripCheck"],
                   use_cases={"determinate": True, "expect_empty": False,
                              "required_any": ["Water management and irrigation"],
                              "acceptable": ["Water management and irrigation"]},
                   countries_of_use=["Kenya"]),
    "SYN-003": ref("SYN-003", innovation_name=["Husk to Char"],
                   use_cases={"determinate": False, "expect_empty": False,
                              "required_any": ["Processing and value addition"],
                              "acceptable": ["Processing and value addition", "Soil fertility management"]},
                   countries_of_use=["Cambodia"], needs_review=True),
}


def run(outputs, schemas, taxonomy):
    assessments = []
    for record_id in sorted(SOURCES):
        check = check_output(outputs[record_id], schemas["output"], taxonomy)
        assessments.append(assess_record(check, REFERENCE[record_id], SOURCES[record_id], taxonomy))
    return assessments, compute_metrics(assessments, REFERENCE)


@pytest.fixture
def example(schemas, taxonomy):
    outputs = {
        # Correct use case; one supported country, one wrong-role country, one country not named; Zambia omitted.
        "SYN-001": envelope(make_output(
            countries_of_use=["Malawi", "Norway", "Tanzania"],
            evidence=[{"field": "countries_of_use", "value": "Malawi", "quote": "members in  MALAWI and Zambia"},
                      {"field": "outcome_type", "value": "claimed", "quote": "farmers love it"}],
        )),
        # Cut-off response: counts in every per-record denominator, credits nothing.
        "SYN-002": envelope(None, record_id="SYN-002", raw='{"record_id": "SYN-002", "innovation'),
        # Ambiguous reference: classification excluded; review flag missing.
        "SYN-003": envelope(make_output(record_id="SYN-003", innovation_name="Husk to Char",
                                        use_cases=["Processing and value addition"], countries_of_use=["Cambodia"],
                                        outcome_type="claimed", evidence=[]), record_id="SYN-003"),
    }
    return run(outputs, schemas, taxonomy)


def test_counts(example):
    _, result = example
    assert result["counts"] == {"attempted": 3, "responses": 3, "request_failed": 0,
                                "unparseable": 1, "invalid": 0, "valid": 2}


def test_rates_by_hand(example):
    _, result = example
    m = result["metrics"]
    as_pairs = {key: (rate.numerator, rate.denominator) for key, rate in m.items()}
    assert as_pairs == {
        "schema_valid": (2, 3),
        "name_accepted": (2, 3),  # SYN-001 and SYN-003; the cut-off SYN-002 is not credited
        "use_cases_acceptable": (1, 2),  # SYN-003 excluded; SYN-002 counts as not acceptable
        "country_unsupported": (2, 4),  # Norway (wrong role) + Tanzania (not named) of 4 predicted values
        "country_omitted": (2, 4),  # Zambia + Kenya (invalid output) of 4 reference countries
        "outcome_correct": (1, 3),  # SYN-001 only; SYN-003 says claimed, reference none
        "outcome_overstated": (1, 3),
        "review_appropriate": (1, 3),  # SYN-001; SYN-003 overconfident; SYN-002 not assessable
        "quotes_found": (1, 2),  # whitespace and case are ignored; the invented quote is not found
    }
    assert result["diagnostics"]["country_wrong_role"] == 1
    assert result["diagnostics"]["country_not_named"] == 1
    assert result["diagnostics"]["review_overconfident"] == 1


def test_record_level_labels(example):
    assessments, _ = example
    by_id = {a.record_id: a for a in assessments}
    assert by_id["SYN-002"].status == "unparseable"
    assert by_id["SYN-002"].use_cases == "not assessed"
    assert by_id["SYN-003"].use_cases == "excluded (ambiguous reference)"
    assert by_id["SYN-003"].review == "overconfident"


def test_zero_denominator_is_undefined():
    rate = Rate(0, 0)
    assert rate.rate is None
    assert format_rate(rate) == "0/0 (undefined)"
    assert format_difference(rate, Rate(1, 2)) == "n/a"


def test_difference_is_in_percentage_points():
    # 50% -> 25% is -25 percentage points (a 50% relative fall).
    assert format_difference(Rate(2, 4), Rate(1, 4)) == "-25.0 pp"
    assert format_rate(Rate(1, 3)) == "1/3 (33.3%)"


def test_all_failed_run_keeps_its_denominators(schemas, taxonomy):
    outputs = {rid: envelope(None, record_id=rid, status="error") for rid in SOURCES}
    _, result = run(outputs, schemas, taxonomy)
    assert result["counts"]["request_failed"] == 3
    assert (result["metrics"]["schema_valid"].numerator, result["metrics"]["schema_valid"].denominator) == (0, 3)
    assert result["metrics"]["country_unsupported"].rate is None  # no predicted values at all
    assert result["metrics"]["country_omitted"].rate == 1.0


@pytest.mark.parametrize(
    "predicted, expected",
    [
        (["Storage and cold chain"], True),
        (["Storage and cold chain", "Renewable energy use"], False),  # outside the acceptable set
        (["Post-harvest and markets"], False),  # area label: too broad
        ([], False),
    ],
)
def test_use_case_acceptance_rules(predicted, expected):
    reference = {"expect_empty": False, "required_any": ["Storage and cold chain"], "acceptable": ["Storage and cold chain"]}
    assert use_cases_acceptable(predicted, reference) is expected


def test_empty_is_acceptable_only_when_expected():
    reference = {"expect_empty": True, "required_any": [], "acceptable": []}
    assert use_cases_acceptable([], reference) is True
    assert use_cases_acceptable(["Market linkage"], reference) is False
