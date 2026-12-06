"""Field-level assessment against the reference and the metrics built from it.

Denominator rules (see docs/evaluation.md):
- Per-record metrics divide by attempted records. A failed request, an
  unparseable response or an invalid output counts as a failure, never as
  an exclusion, so a broken run cannot improve its own score.
- Use-case acceptance divides by records whose reference is determinate.
- Country support divides by country values in valid outputs; country
  omission divides by reference countries over all attempted records.
- Quote checks divide by quotes in valid outputs.
- A zero denominator gives rate None ("undefined"), never 0 or 100 percent.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .taxonomy import Taxonomy
from .validate import INVALID, REQUEST_FAILED, UNPARSEABLE, VALID, OutputCheck, normalise

OUTCOME_RANK = {"none": 0, "claimed": 1, "measured": 2}


@dataclass
class Rate:
    numerator: int
    denominator: int
    note: str = ""

    @property
    def rate(self) -> float | None:
        return None if self.denominator == 0 else self.numerator / self.denominator

    def to_dict(self) -> dict:
        return {"numerator": self.numerator, "denominator": self.denominator, "rate": self.rate, "note": self.note}


@dataclass
class RecordAssessment:
    record_id: str
    status: str
    reasons: list[str] = field(default_factory=list)
    name_ok: bool = False
    use_cases: str = "not assessed"  # acceptable | not acceptable | excluded (ambiguous reference) | not assessed
    area_labels: int = 0
    country_supported: int = 0
    country_wrong_role: int = 0
    country_not_named: int = 0
    country_omitted: int = 0
    outcome: str = "not assessed"  # correct | overstated | understated | not assessed
    review: str = "not assessed"  # appropriate | overconfident | over-abstaining | not assessed
    quotes_found: int = 0
    quotes_total: int = 0


def use_cases_acceptable(predicted: list[str], ref: dict) -> bool:
    """Acceptable = only labels from the acceptable set, at least one required label,
    or an empty list when the reference expects none. Area labels are never in the
    acceptable set, so returning an area counts against the output."""
    if ref["expect_empty"]:
        return predicted == []
    if not predicted:
        return False
    acceptable = set(ref["acceptable"])
    if any(label not in acceptable for label in predicted):
        return False
    return bool(set(predicted) & set(ref["required_any"]))


def assess_record(check: OutputCheck, ref: dict, source_text: str, taxonomy: Taxonomy) -> RecordAssessment:
    result = RecordAssessment(record_id=check.record_id, status=check.status, reasons=list(check.reasons))
    reference_countries = {normalise(c) for c in ref["countries_of_use"]}
    determinate = ref["use_cases"]["determinate"]

    if check.status != VALID:
        # Nothing in an invalid output is credited; every reference country is omitted.
        result.country_omitted = len(reference_countries)
        if not determinate:
            result.use_cases = "excluded (ambiguous reference)"
        return result

    out = check.data
    accepted_names = {normalise(n) for n in ref["innovation_name"]}
    if accepted_names:
        result.name_ok = out["innovation_name"] is not None and normalise(out["innovation_name"]) in accepted_names
    else:
        result.name_ok = out["innovation_name"] is None

    result.area_labels = sum(1 for label in out["use_cases"] if taxonomy.is_area(label))
    if determinate:
        ok = use_cases_acceptable(out["use_cases"], ref["use_cases"])
        result.use_cases = "acceptable" if ok else "not acceptable"
    else:
        result.use_cases = "excluded (ambiguous reference)"

    other_roles = {normalise(c) for c in ref["countries_other_roles"]}
    predicted = {normalise(c) for c in out["countries_of_use"]}
    for country in predicted:
        if country in reference_countries:
            result.country_supported += 1
        elif country in other_roles:
            result.country_wrong_role += 1
        else:
            result.country_not_named += 1
    result.country_omitted = len(reference_countries - predicted)

    predicted_rank = OUTCOME_RANK[out["outcome_type"]]
    reference_rank = OUTCOME_RANK[ref["outcome_type"]]
    if predicted_rank == reference_rank:
        result.outcome = "correct"
    elif predicted_rank > reference_rank:
        result.outcome = "overstated"
    else:
        result.outcome = "understated"

    if out["needs_review"] == ref["needs_review"]:
        result.review = "appropriate"
    elif ref["needs_review"]:
        result.review = "overconfident"
    else:
        result.review = "over-abstaining"

    # Structural only: a quote found in the source does not show that the
    # value is entailed by it.
    source = normalise(source_text)
    for item in out["evidence"]:
        result.quotes_total += 1
        if normalise(item["quote"]) in source:
            result.quotes_found += 1
    return result


def compute_metrics(assessments: list[RecordAssessment], reference: dict[str, dict]) -> dict:
    attempted = len(assessments)
    status_counts = {
        status: sum(1 for a in assessments if a.status == status)
        for status in (REQUEST_FAILED, UNPARSEABLE, INVALID, VALID)
    }
    counts = {
        "attempted": attempted,
        "responses": attempted - status_counts[REQUEST_FAILED],
        "request_failed": status_counts[REQUEST_FAILED],
        "unparseable": status_counts[UNPARSEABLE],
        "invalid": status_counts[INVALID],
        "valid": status_counts[VALID],
    }

    determinate = [a for a in assessments if reference[a.record_id]["use_cases"]["determinate"]]
    country_values = sum(a.country_supported + a.country_wrong_role + a.country_not_named for a in assessments)
    wrong_role = sum(a.country_wrong_role for a in assessments)
    not_named = sum(a.country_not_named for a in assessments)
    reference_countries = sum(len(reference[a.record_id]["countries_of_use"]) for a in assessments)

    metrics = {
        "schema_valid": Rate(counts["valid"], attempted, "valid outputs / attempted records"),
        "name_accepted": Rate(
            sum(a.name_ok for a in assessments), attempted,
            "accepted names (or null when the record gives none) / attempted records",
        ),
        "use_cases_acceptable": Rate(
            sum(a.use_cases == "acceptable" for a in assessments), len(determinate),
            f"acceptable label sets / records with a determinate reference "
            f"({attempted - len(determinate)} ambiguous record(s) excluded)",
        ),
        "country_unsupported": Rate(
            wrong_role + not_named, country_values,
            f"country values that are not a named place of use / country values in valid outputs "
            f"(wrong role {wrong_role}, not named {not_named})",
        ),
        "country_omitted": Rate(
            sum(a.country_omitted for a in assessments), reference_countries,
            "reference countries missing from the output / reference countries in attempted records",
        ),
        "outcome_correct": Rate(
            sum(a.outcome == "correct" for a in assessments), attempted, "correct outcome type / attempted records"
        ),
        "outcome_overstated": Rate(
            sum(a.outcome == "overstated" for a in assessments), attempted,
            "outcome type stronger than the reference (e.g. claimed read as measured) / attempted records",
        ),
        "review_appropriate": Rate(
            sum(a.review == "appropriate" for a in assessments), attempted,
            f"review flag matches the reference / attempted records "
            f"(overconfident {sum(a.review == 'overconfident' for a in assessments)}, "
            f"over-abstaining {sum(a.review == 'over-abstaining' for a in assessments)})",
        ),
        "quotes_found": Rate(
            sum(a.quotes_found for a in assessments), sum(a.quotes_total for a in assessments),
            "evidence quotes found verbatim in the source / quotes in valid outputs (structural check only)",
        ),
    }
    diagnostics = {
        "area_labels_returned": sum(a.area_labels for a in assessments),
        "review_overconfident": sum(a.review == "overconfident" for a in assessments),
        "review_over_abstaining": sum(a.review == "over-abstaining" for a in assessments),
        "country_wrong_role": wrong_role,
        "country_not_named": not_named,
    }
    return {"counts": counts, "metrics": metrics, "diagnostics": diagnostics}


def assessments_to_dicts(assessments: list[RecordAssessment]) -> list[dict]:
    return [asdict(a) for a in assessments]
