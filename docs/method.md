# Method

This page defines the demonstration task, the conventions for missing information, the demonstration taxonomy, the error types and the prompt changes. Evidence labels used throughout:

- **Documented work**: supported by my working notes and change logs from the FAO work.
- **Reported result**: an outcome stated at the time but not reproduced here.
- **New public demonstration**: prompts, records, code and fixtures written for this repository.

## Task

Input: one short free-text record about an agricultural innovation ([schemas/record.schema.json](../schemas/record.schema.json)).

Output: one JSON object ([schemas/output.schema.json](../schemas/output.schema.json)).

| Field | Meaning | When the source is silent |
|---|---|---|
| `record_id` | Copied from the input | Never silent |
| `innovation_name` | Name of the innovation itself, not the organisation running it | `null`, plus a review flag |
| `use_cases` | Up to 3 narrow labels from the demonstration taxonomy: the need served | `[]` if no label fits, plus a review flag |
| `countries_of_use` | Countries the record names as places of use or pilots | `[]` |
| `outcome_type` | `measured`, `claimed` or `none` | `none` |
| `evidence` | One `{field, value, quote}` per value returned | `[]` when nothing is returned |
| `needs_review` | `true` only for the three review cases below | `false` |
| `review_reason` | One sentence when `needs_review` is `true`, otherwise `null` | `null` |

These fields were chosen for the demonstration. They are not the production schema of any institution.

## Missing information

Three things are kept apart:

1. **Required keys.** All eight keys must be present. A missing key makes the output invalid.
2. **Values that must be supported.** A name, a label, a country or a `measured`/`claimed` outcome must be supported by the record. An unsupported value is penalised even when the output is structurally complete.
3. **Legitimate empties.** `null`, `[]` and `none` are correct answers when the record is silent, and the evaluator scores them as correct when the reference agrees.

Schema completeness never rewards invention: a filled-in country that the record does not name counts against the output, while an empty list for a silent record counts as correct.

**Review flag.** `needs_review` is `true` only when (a) the record does not say what the innovation is or does, (b) no label fits, or (c) the record supports two readings of what the innovation is mainly for. Missing countries, users or outcomes are normal and are not a reason for review.

## Demonstration taxonomy

[data/synthetic/demo_taxonomy.json](../data/synthetic/demo_taxonomy.json), version `demo-0.1`. It was written for this repository and is not an institutional taxonomy. It has 6 areas and 19 narrow labels, each with inclusion and exclusion notes.

- **Multi-label**, at most 3 labels.
- **Narrow labels only.** Areas are a grouping, so returning an area counts as too broad.
- **The need served, not the technology.** A solar-powered cold room serves storage; solar power is how it works.
- **One label per area first.** A second label from the same area only if it is also a main purpose.
- **Overlaps.** Where more than one label is defensible, the reference lists all of them as acceptable and requires at least one core label. An output is not penalised for choosing a valid alternative.
- **No fit.** Return `[]` and flag review.
- **Genuine ambiguity.** If the annotator cannot settle which labels are required, the reference is marked non-determinate. That record is left out of the classification rate, reported as excluded, and a review flag is expected.

## Error types

| # | Error type | Evidence | What it looked like | Rule in demo_v2 | Demo records |
|---|---|---|---|---|---|
| 1 | Response cut off before the answer was complete | Documented work | Output limits were too low once the model's reasoning used part of the budget, so some fields were never filled | Not a prompt rule. The evaluator keeps cut-off responses as unparseable failures | SYN-015 (v1) |
| 2 | Too many labels, including broad parent terms | Documented work | Prompts said "select all that are relevant" with no limit, and the label list given to the model was flat | Narrow labels only, one per area first, at most 3, area map in the prompt | SYN-002, 003, 005, 008, 010, 013 |
| 3 | No scope or evidence rule per field | Documented work | Prompts did not say what a field excludes, that values must come from the text, or that a field may stay empty | Scope lines per field; "use only what the record states"; explicit empty values | All |
| 4 | Countries inferred beyond the text | Documented work | Countries derived from regions or from "global"/"worldwide" | Do not infer from regions, lakes, continents or "worldwide" | SYN-005, 008, 010 |
| 5 | Country in another role counted as a place of use | Documented work (as a rule change) | Each named country's role had to be checked; partner and funder countries are not places of use | Check each country's role; leave out funder, developer, partner and origin-of-idea countries | SYN-003, 006, 013, 016 |
| 6 | Generated provenance details | Documented work | Generated text included a model name and date that the model made up | Not in this schema. Provenance belongs in run metadata (see the results reports) | None |
| 7 | Parent terms repeated after the hierarchy was applied | Documented work | A step after the prompt stored a parent once per child label | Prompting alone does not fix this. The evaluator counts area labels returned | Diagnostic only |
| 8 | A failed call silently skipped later steps | Documented work | No retry and no warning, so records were left half filled | The evaluator keeps failed requests in every per-record denominator | Tests |
| 9 | Strict evidence rules leave fields empty | Documented work (trade-off raised by a developer) | Fields with no textual evidence stayed empty, which is correct but less complete | Missing details are not a reason for review | SYN-002 (v2) |
| 10 | Organisation name returned as the innovation name | New public demonstration | | Name the innovation itself | SYN-007 |
| 11 | Target, testimonial or promotion read as a measured result | New public demonstration | | Definitions of `measured`, `claimed`, `none`; reach counts are not outcomes | SYN-003, 008, 010 |
| 12 | Labels forced when none fits; no review flag | New public demonstration | | No fit gives `[]` and a review flag | SYN-009, 011, 012 |

The FAO examples are described in general terms only. The original prompts, records, outputs and counts are internal and are not included.

## Prompt changes as decisions (demo_v1 to demo_v2)

[prompts/demo_v1.md](../prompts/demo_v1.md) is a deliberately loose baseline written for this repository. [prompts/demo_v2.md](../prompts/demo_v2.md) adds the rules below. All changes were made together, so they form one combined revision; no ablation isolates a single rule.

No model has been run with either prompt. The "Outcome" column therefore reports only what the fixture comparison can show: that the evaluator detects the error when it is present.

| Observed error | Hypothesis | Change | Expected effect | Evaluation | Outcome | Trade-off |
|---|---|---|---|---|---|---|
| Too many or too broad labels (#2) | With no limit and a flat list, the model lists everything loosely related and cannot see which terms are broad | Narrow labels only; one per area first; at most 3; area map | Fewer, narrower labels | Use-case acceptance on determinate references; area labels returned | Not measured with a model. The evaluator flags extra or broad labels on SYN-002, 003, 005, 008, 010 and 013 in the v1 fixtures | A genuine second purpose in the same area may be dropped |
| Labels describe the technology (#2) | "Relevant" invites labels for how the innovation works | "The need served, not the technology" with exclusion notes | Boundary cases resolved by need | SYN-005 | Not measured with a model | Some records state the need only through the technology |
| Countries beyond the text (#4) | "Where it is relevant" invites geographic inference | Named places of use only; no inference from regions or "worldwide" | No country values that the record does not name | Country values not named in the source | Not measured with a model. Flags SYN-002, 005, 008, 010 in v1 | A country mentioned only in passing may be left out |
| Wrong-role countries (#5) | The model treats every named country as relevant | Check each country's role | Funder and developer countries left out | Wrong-role country values | Not measured with a model. Flags SYN-003, 006, 013, 016 in v1 | Role checks add reading load; a late mention can be missed (SYN-015 v2 fixture) |
| Claims read as results (#11) | "Outcome" is undefined, so any benefit sentence counts | Definitions of each value; reach counts excluded | Targets and promotion classed as claimed | Outcome type correct and overstated | Not measured with a model. SYN-010 v2 fixture shows the error persisting | Borderline operational figures stay hard to classify |
| Organisation versus innovation (#10) | "Innovation name" is not defined | Name the innovation, not the organisation | Correct name when both appear | Name accepted | Not measured with a model | None expected |
| Forced labels and silent uncertainty (#12) | No permitted empty answer and no review criteria | Empty answers allowed; three review cases defined | Review flags on SYN-009, 011, 012 only | Review flag appropriate, overconfident, over-abstaining | Not measured with a model. SYN-002 v2 fixture shows over-abstention | More review flags if the model over-applies the rule |

## Relationship to the FAO work

At FAO the same loop ran on production prompts, in this order (Documented work, November 2026):

1. Reviewed the prompts and a sample of logged model calls, and listed problems per field.
2. Raised output limits and fixed contradictory or broken instructions.
3. Added a scope line, an evidence-only rule, an explicit empty answer and limits to the taxonomy prompts.
4. Changed the country rule to every named place of use, with each country's role checked.
5. Moved two classification prompts to narrow terms with one per area first, and added an area map because the term list given to the model was flat.
6. Removed model-written names and dates from generated text, and moved one prompt off a retired model.

Most changes were checked in small runs on a staging site; the rest were checked by reading the saved configuration. Existing tagging was analysed to choose the limits. In the staging runs the revised prompts stayed within their limits, and fields without textual evidence stayed empty (Reported result). Those runs used internal records, so they cannot be reproduced here, and this repository makes no claim about their size of effect. Earlier versions were kept so that every change could be rolled back.
