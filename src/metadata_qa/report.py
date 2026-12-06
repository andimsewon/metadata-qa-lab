"""Markdown and JSON reports. Every number comes from the comparison result."""

from __future__ import annotations

import json

from .evaluate import Rate

LABELS = {
    "schema_valid": ("Schema-valid outputs", "higher"),
    "name_accepted": ("Innovation name accepted", "higher"),
    "use_cases_acceptable": ("Use-case labels acceptable", "higher"),
    "country_unsupported": ("Country values not a named place of use", "lower"),
    "country_omitted": ("Reference countries omitted", "lower"),
    "outcome_correct": ("Outcome type correct", "higher"),
    "outcome_overstated": ("Outcome type overstated", "lower"),
    "review_appropriate": ("Review flag appropriate", "higher"),
    "quotes_found": ("Evidence quotes found in the source (structural only)", "higher"),
}
README_METRICS = (
    "schema_valid",
    "name_accepted",
    "use_cases_acceptable",
    "country_unsupported",
    "country_omitted",
    "outcome_correct",
    "review_appropriate",
)


def format_rate(rate: Rate) -> str:
    if rate.rate is None:
        return f"{rate.numerator}/{rate.denominator} (undefined)"
    return f"{rate.numerator}/{rate.denominator} ({rate.rate * 100:.1f}%)"


def format_difference(first: Rate, second: Rate) -> str:
    """Absolute difference in percentage points, not a relative change."""
    if first.rate is None or second.rate is None:
        return "n/a"
    points = (second.rate - first.rate) * 100
    return f"{points:+.1f} pp"


def metrics_table(result: dict, keys: tuple[str, ...] | list[str], with_direction: bool = True) -> str:
    names = list(result["runs"])
    header = ["Measure"] + ([] if not with_direction else ["Better"]) + names
    two_runs = len(names) == 2
    if two_runs:
        header.append(f"{names[1]} vs {names[0]}")
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for key in keys:
        label, better = LABELS[key]
        rates = [result["runs"][name]["metrics"][key] for name in names]
        cells = [label] + ([better] if with_direction else []) + [format_rate(r) for r in rates]
        if two_runs:
            cells.append(format_difference(rates[0], rates[1]))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def readme_table(result: dict) -> str:
    return metrics_table(result, README_METRICS)


def _counts_table(result: dict) -> str:
    names = list(result["runs"])
    rows = [
        ("Attempted records", "attempted"),
        ("Responses received", "responses"),
        ("Failed requests", "request_failed"),
        ("Unparseable responses", "unparseable"),
        ("Invalid outputs (schema or labels)", "invalid"),
        ("Valid outputs (semantically assessed)", "valid"),
    ]
    lines = ["| Count | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for label, key in rows:
        lines.append(f"| {label} | " + " | ".join(str(result["runs"][n]["counts"][key]) for n in names) + " |")
    return "\n".join(lines)


def _record_table(run: dict) -> str:
    lines = [
        "| Record | Status | Name | Use cases | Countries: supported / wrong role / not named / omitted | Outcome | Review flag | Quotes found |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for rec in run["records"]:
        if rec["status"] != "valid":
            lines.append(
                f"| {rec['record_id']} | {rec['status']} | no | {rec['use_cases']} | "
                f"0 / 0 / 0 / {rec['country_omitted']} | not assessed | not assessed | - |"
            )
            continue
        lines.append(
            f"| {rec['record_id']} | valid | {'yes' if rec['name_ok'] else 'no'} | {rec['use_cases']} | "
            f"{rec['country_supported']} / {rec['country_wrong_role']} / {rec['country_not_named']} / {rec['country_omitted']} | "
            f"{rec['outcome']} | {rec['review']} | {rec['quotes_found']}/{rec['quotes_total']} |"
        )
    return "\n".join(lines)


def _notes_table(result: dict) -> str:
    first = next(iter(result["runs"].values()))
    lines = ["| Measure | Unit and denominator |", "|---|---|"]
    for key, rate in first["metrics"].items():
        note = rate.note.split(" (")[0] if key in ("use_cases_acceptable", "country_unsupported", "review_appropriate") else rate.note
        lines.append(f"| {LABELS[key][0]} | {note} |")
    return "\n".join(lines)


def render_markdown(result: dict) -> str:
    prov = result["provenance"]
    names = list(result["runs"])
    out = [f"# Evaluation report: {prov['run_type_label']}", ""]
    if prov["run_type"] == "fixture":
        out += [
            "> **Run type: illustrative fixture evaluation.** The outputs below were written by hand to exercise "
            "the evaluator. They are not model responses. Differences between the two columns show what the "
            "evaluator detects; they do not show that one prompt improves a model.",
            "",
        ]
    out += ["## Provenance", "", "| Field | Value |", "|---|---|"]
    out.append(f"| Run ID | `{prov['run_id']}` |")
    out.append(f"| Date (UTC) | {prov['date_utc']} |")
    out.append(f"| Run type | {prov['run_type_label']} |")
    out.append(f"| Configuration | `{prov['config']}` |")
    rec = prov["records"]
    out.append(f"| Record set | `{rec['path']}`, {rec['count']} records, sha256 `{rec['sha256'][:12]}` |")
    out.append(f"| Split | {rec['split']} |")
    ref = prov["reference"]
    out.append(f"| Reference | `{ref['path']}`, sha256 `{ref['sha256'][:12]}` |")
    out.append(f"| Annotation status | {ref['annotation_status']} |")
    tax = prov["taxonomy"]
    out.append(f"| Taxonomy | `{tax['path']}`, version {tax['version']}, sha256 `{tax['sha256'][:12]}` |")
    for run in prov["runs"]:
        out.append(f"| Prompt {run['name']} | `{run['prompt']}`, sha256 `{run['prompt_sha256'][:12]}` |")
        out.append(f"| Outputs {run['name']} | `{run['outputs']}`, sha256 `{run['outputs_sha256'][:12]}` |")
    model = prov["model"]
    out.append(f"| Model | {model if isinstance(model, str) else json.dumps(model)} |")
    out.append(f"| Evaluator | metadata_qa {prov['evaluator_version']}, Python {prov['python']}, jsonschema {prov['jsonschema']} |")
    out += ["", "## Counts", "", _counts_table(result), ""]
    out += ["## Results", "", "Counts are shown next to every rate. Differences are absolute percentage points (pp).", ""]
    out += [metrics_table(result, list(LABELS)), ""]
    out += ["### Units and denominators", "", _notes_table(result), ""]
    out += ["## Diagnostics", "", "| Diagnostic | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for key, label in (
        ("country_wrong_role", "Country values from another role (funder, developer, origin of idea)"),
        ("country_not_named", "Country values not named in the source"),
        ("area_labels_returned", "Area labels returned instead of narrow labels"),
        ("review_overconfident", "Review needed but not flagged (overconfident)"),
        ("review_over_abstaining", "Review flagged without need (over-abstaining)"),
    ):
        out.append(f"| {label} | " + " | ".join(str(result["runs"][n]["diagnostics"][key]) for n in names) + " |")
    out.append("")
    for name in names:
        run = result["runs"][name]
        out += [f"## Per-record results: {name}", "", _record_table(run), ""]
        problems = [r for r in run["records"] if r["status"] != "valid"]
        if problems:
            out += ["Outputs that could not be assessed:", ""]
            for r in problems:
                out.append(f"- {r['record_id']} ({r['status']}): " + "; ".join(r["reasons"]))
            out.append("")
    out += [
        "## Scope",
        "",
        f"- {rec['count']} synthetic records, all used while writing the prompts and fixtures. "
        "This is a development-set check, not a held-out test.",
        "- Reference labels have not been reviewed by a second person.",
        "- The quote check confirms that a quote occurs in the source. It does not confirm that the quote supports the value.",
    ]
    if prov["run_type"] == "fixture":
        out.append("- No model was called. Nothing here measures prompt effectiveness.")
    out.append("")
    return "\n".join(out)


def to_json(result: dict) -> str:
    def convert(obj):
        if isinstance(obj, Rate):
            return obj.to_dict()
        raise TypeError(type(obj))

    return json.dumps(result, indent=2, ensure_ascii=False, default=convert) + "\n"
