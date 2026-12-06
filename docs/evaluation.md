# Evaluation

How outputs are checked, what each number means, and how to run it. All results in this repository come from an **illustrative fixture evaluation**: the outputs in `examples/outputs/` were written by hand and no model was called.

## Rubric

Each criterion is reported on its own. There is no combined score.

| Dimension | Question | Assessment | Measures |
|---|---|---|---|
| Schema validity | Does the output parse and meet its contract? | valid, invalid (with reasons), unparseable, request failed | Schema-valid outputs |
| Source grounding | Is each value supported by the record? | per country value: supported, wrong role, not named; per record: outcome correct, overstated, understated | Country values not a named place of use; Outcome type correct; Outcome type overstated |
| Classification | Are the labels allowed and consistent with the taxonomy rules? | acceptable, not acceptable, excluded (ambiguous reference) | Use-case labels acceptable |
| Field coverage | Were source-supported facts kept? | per reference country: present or omitted; name accepted or not | Reference countries omitted; Innovation name accepted |
| Uncertainty handling | Did the output abstain or flag review when it should? | appropriate, overconfident, over-abstaining | Review flag appropriate |
| Quote presence | Does each evidence quote occur in the record? | found, not found | Evidence quotes found in the source (structural only) |

**Unit of assessment.** Assessment is field-level. No free-text summary is generated, so there is no claim decomposition. Each predicted country is one value; name, label set, outcome type and review flag are one judgement per record.

## Order of checks for one output

1. `status` is `error` → **request failed**. No response exists.
2. `raw_output` is not a JSON object → **unparseable**. Nothing is repaired: code fences, trailing text and cut-off responses all fail here. The raw text is kept in the report.
3. The object breaks [schemas/output.schema.json](../schemas/output.schema.json), has a different `record_id`, or uses a label that is not in the taxonomy → **invalid**, with every reason listed.
4. Otherwise → **valid**, and the fields are compared with the reference.

An area name is a known label, so it passes step 3, but it is never in the acceptable set, so the classification check counts it as too broad.

## Definitions and denominators

| Measure | Numerator | Denominator |
|---|---|---|
| Schema-valid outputs | valid outputs | attempted records |
| Innovation name accepted | valid outputs whose name matches an accepted name, or is `null` when the reference has none | attempted records |
| Use-case labels acceptable | valid outputs whose label set is acceptable | attempted records with a determinate reference |
| Country values not a named place of use | predicted country values that are in another role or not named as a place of use | predicted country values in valid outputs |
| Reference countries omitted | reference countries of use missing from the output | reference countries of use, over all attempted records |
| Outcome type correct | valid outputs with the reference outcome type | attempted records |
| Outcome type overstated | valid outputs stronger than the reference (`none` < `claimed` < `measured`) | attempted records |
| Review flag appropriate | valid outputs whose `needs_review` matches the reference | attempted records |
| Evidence quotes found in the source | quotes that occur in the record | quotes in valid outputs |

**A label set is acceptable** when every label is in the reference's acceptable set and at least one label is in its required set; or, when the reference expects no label, when the list is empty.

**Comparisons.** Names, countries and quotes are compared after lower-casing and collapsing whitespace. There is no fuzzy matching, so a valid spelling variant that is not in the reference counts as wrong. Countries are judged only against the reference lists: a country in `countries_other_roles` is "wrong role"; any other unlisted country is "not named".

## Failures, ambiguity and empty values

- **Failed requests, unparseable and invalid outputs stay in every per-record denominator** and are credited with nothing. All their reference countries count as omitted. Dropping them would let a run with more failures report a better rate.
- **Ambiguous references** (`determinate: false`) are excluded only from the classification rate, and the report says how many were excluded. They still count everywhere else.
- **Empty predictions** are judged like any other value. `[]` is correct when the reference expects no label or no country, and wrong otherwise.
- **Zero denominators** give an undefined rate, shown as `0/0 (undefined)` and stored as `null`. They are never shown as 0% or 100%.
- **Differences** between runs are absolute percentage points (pp). Where the denominators differ between runs (country values, quotes), the counts are shown so the change can be read correctly.

## What is automated and what is judgement

Automated: parsing, schema checks, ID alignment, label membership, string comparison against reference lists, quote presence, counting and report generation.

Judgement: the reference labels themselves. Which countries are places of use, which labels are acceptable, which outcome type applies and when review is needed were decided by the annotator. They were written for this demonstration with an AI assistant and **have not been reviewed by a second person**. No model is used as a judge.

The quote check only shows that a quote occurs in the record. It does not show that the quote supports the value next to it.

## Consistency checks that stop the run

The evaluator raises an error, instead of scoring, when:

- a records, reference or outputs file is missing or not valid JSON Lines;
- a record ID is missing or repeated;
- the reference, the records and each outputs file do not cover exactly the same IDs;
- an annotation breaks [schemas/reference.schema.json](../schemas/reference.schema.json), uses a label that is not a narrow label, or lists a name or country that does not occur in the record;
- an output file's `prompt_version` differs from the run name in the configuration;
- fixture and model outputs are mixed, or a model run is configured without model details.

## Output files

Each line of an outputs file is an envelope ([schemas/run_output.schema.json](../schemas/run_output.schema.json)):

```json
{"record_id": "SYN-001", "source": "fixture", "prompt_version": "demo_v2", "status": "ok", "raw_output": "{...}", "fixture_note": "Correct."}
```

`raw_output` holds the response text exactly as returned. A failed request has `"status": "error"`, `"raw_output": null` and an `error` text. Real model outputs would use `"source": "model"` and may add `model`, `settings`, `started_at` and `duration_s`.

## Comparable runs

Fixed across the two runs here: the 16 records, the reference file, taxonomy `demo-0.1`, the output schema and the evaluator version. Every report records file paths and SHA-256 hashes for these, plus the prompt and output files. For a model run, the configuration must also give the model identifier and generation settings; a seed alone would not make a hosted model reproducible.

## Commands

Run from the repository root:

```bash
python -m metadata_qa.demo                                   # fixture comparison, writes results/
python -m metadata_qa.demo --config configs/fixture_demo.json --out /tmp/qa
python -m metadata_qa.prompts prompts/demo_v2.md SYN-005     # print a filled prompt
python -m pytest
```

The demo writes `results/fixture_demo_report.md` and `results/fixture_demo_metrics.json`. A new run gets a new run ID and date; the counts only change if an input file changes, and the hashes in the report show which.

## Tested environment

Run on 6 December 2026 in clean virtual environments: Python 3.11.18 and 3.13.18, with jsonschema 4.26.0 and pytest 9.2.0, and on Python 3.11 with the lowest declared versions (jsonschema 4.18.0, pytest 8.0.0). No lockfile is provided.
