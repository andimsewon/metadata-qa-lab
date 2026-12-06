# Evaluation report: Illustrative fixture evaluation

> **Run type: illustrative fixture evaluation.** The outputs below were written by hand to exercise the evaluator. They are not model responses. Differences between the two columns show what the evaluator detects; they do not show that one prompt improves a model.

## Provenance

| Field | Value |
|---|---|
| Run ID | `fixture-20261206T165159Z-59f86646` |
| Date (UTC) | 2026-12-06T16:51:59+00:00 |
| Run type | Illustrative fixture evaluation |
| Configuration | `configs/fixture_demo.json` |
| Record set | `data/synthetic/records.jsonl`, 16 records, sha256 `59f8664617d3` |
| Split | development set: all 16 records were seen while writing the prompts, references and fixtures |
| Reference | `data/synthetic/reference.jsonl`, sha256 `7b4e1f00dccc` |
| Annotation status | written for this demonstration in December 2026 with an AI assistant; not reviewed by a second person |
| Taxonomy | `data/synthetic/demo_taxonomy.json`, version demo-0.1, sha256 `8c7d3ca8a2bd` |
| Prompt demo_v1 | `prompts/demo_v1.md`, sha256 `71ac720e2e42` |
| Outputs demo_v1 | `examples/outputs/demo_v1.fixture.jsonl`, sha256 `e3037033b94f` |
| Prompt demo_v2 | `prompts/demo_v2.md`, sha256 `aa1057068702` |
| Outputs demo_v2 | `examples/outputs/demo_v2.fixture.jsonl`, sha256 `641b556fe960` |
| Model | not applicable (fixture outputs) |
| Evaluator | metadata_qa 0.1.0, Python 3.13.18, jsonschema 4.26.0 |

## Counts

| Count | demo_v1 | demo_v2 |
|---|---|---|
| Attempted records | 16 | 16 |
| Responses received | 16 | 16 |
| Failed requests | 0 | 0 |
| Unparseable responses | 1 | 0 |
| Invalid outputs (schema or labels) | 1 | 0 |
| Valid outputs (semantically assessed) | 14 | 16 |

## Results

Counts are shown next to every rate. Differences are absolute percentage points (pp).

| Measure | Better | demo_v1 | demo_v2 | demo_v2 vs demo_v1 |
|---|---|---|---|---|
| Schema-valid outputs | higher | 14/16 (87.5%) | 16/16 (100.0%) | +12.5 pp |
| Innovation name accepted | higher | 12/16 (75.0%) | 16/16 (100.0%) | +25.0 pp |
| Use-case labels acceptable | higher | 5/15 (33.3%) | 15/15 (100.0%) | +66.7 pp |
| Country values not a named place of use | lower | 11/25 (44.0%) | 0/16 (0.0%) | -44.0 pp |
| Reference countries omitted | lower | 3/17 (17.6%) | 1/17 (5.9%) | -11.8 pp |
| Outcome type correct | higher | 11/16 (68.8%) | 15/16 (93.8%) | +25.0 pp |
| Outcome type overstated | lower | 3/16 (18.8%) | 1/16 (6.2%) | -12.5 pp |
| Review flag appropriate | higher | 11/16 (68.8%) | 15/16 (93.8%) | +25.0 pp |
| Evidence quotes found in the source (structural only) | higher | 21/23 (91.3%) | 59/59 (100.0%) | +8.7 pp |

### Units and denominators

| Measure | Unit and denominator |
|---|---|
| Schema-valid outputs | valid outputs / attempted records |
| Innovation name accepted | accepted names (or null when the record gives none) / attempted records |
| Use-case labels acceptable | acceptable label sets / records with a determinate reference |
| Country values not a named place of use | country values that are not a named place of use / country values in valid outputs |
| Reference countries omitted | reference countries missing from the output / reference countries in attempted records |
| Outcome type correct | correct outcome type / attempted records |
| Outcome type overstated | outcome type stronger than the reference (e.g. claimed read as measured) / attempted records |
| Review flag appropriate | review flag matches the reference / attempted records |
| Evidence quotes found in the source (structural only) | evidence quotes found verbatim in the source / quotes in valid outputs (structural check only) |

## Diagnostics

| Diagnostic | demo_v1 | demo_v2 |
|---|---|---|
| Country values from another role (funder, developer, origin of idea) | 4 | 0 |
| Country values not named in the source | 7 | 0 |
| Area labels returned instead of narrow labels | 1 | 0 |
| Review needed but not flagged (overconfident) | 3 | 0 |
| Review flagged without need (over-abstaining) | 0 | 1 |

## Per-record results: demo_v1

| Record | Status | Name | Use cases | Countries: supported / wrong role / not named / omitted | Outcome | Review flag | Quotes found |
|---|---|---|---|---|---|---|---|
| SYN-001 | valid | yes | acceptable | 2 / 0 / 0 / 0 | correct | appropriate | 2/2 |
| SYN-002 | valid | yes | not acceptable | 0 / 0 / 1 / 0 | overstated | appropriate | 1/2 |
| SYN-003 | valid | yes | not acceptable | 1 / 1 / 0 / 0 | overstated | appropriate | 2/2 |
| SYN-004 | invalid | no | not assessed | 0 / 0 / 0 / 1 | not assessed | not assessed | - |
| SYN-005 | valid | yes | not acceptable | 1 / 0 / 1 / 0 | correct | appropriate | 2/2 |
| SYN-006 | valid | yes | acceptable | 2 / 1 / 0 / 0 | correct | appropriate | 2/2 |
| SYN-007 | valid | no | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 1/1 |
| SYN-008 | valid | yes | not acceptable | 1 / 0 / 3 / 0 | overstated | appropriate | 2/2 |
| SYN-009 | valid | no | not acceptable | 0 / 0 / 0 / 0 | correct | overconfident | 1/1 |
| SYN-010 | valid | yes | not acceptable | 1 / 0 / 2 / 0 | correct | appropriate | 1/1 |
| SYN-011 | valid | yes | excluded (ambiguous reference) | 1 / 0 / 0 / 0 | correct | overconfident | 1/1 |
| SYN-012 | valid | yes | not acceptable | 1 / 0 / 0 / 0 | correct | overconfident | 1/1 |
| SYN-013 | valid | yes | not acceptable | 1 / 1 / 0 / 0 | correct | appropriate | 2/2 |
| SYN-014 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 1/2 |
| SYN-015 | unparseable | no | not assessed | 0 / 0 / 0 / 2 | not assessed | not assessed | - |
| SYN-016 | valid | yes | acceptable | 1 / 1 / 0 / 0 | correct | appropriate | 2/2 |

Outputs that could not be assessed:

- SYN-004 (invalid): unknown use-case label: 'Climate-smart agriculture'
- SYN-015 (unparseable): not valid JSON: Unterminated string starting at at char 277

## Per-record results: demo_v2

| Record | Status | Name | Use cases | Countries: supported / wrong role / not named / omitted | Outcome | Review flag | Quotes found |
|---|---|---|---|---|---|---|---|
| SYN-001 | valid | yes | acceptable | 2 / 0 / 0 / 0 | correct | appropriate | 5/5 |
| SYN-002 | valid | yes | acceptable | 0 / 0 / 0 / 0 | correct | over-abstaining | 2/2 |
| SYN-003 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 5/5 |
| SYN-004 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 4/4 |
| SYN-005 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 4/4 |
| SYN-006 | valid | yes | acceptable | 2 / 0 / 0 / 0 | correct | appropriate | 5/5 |
| SYN-007 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 4/4 |
| SYN-008 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 4/4 |
| SYN-009 | valid | yes | acceptable | 0 / 0 / 0 / 0 | correct | appropriate | 0/0 |
| SYN-010 | valid | yes | acceptable | 1 / 0 / 0 / 0 | overstated | appropriate | 4/4 |
| SYN-011 | valid | yes | excluded (ambiguous reference) | 1 / 0 / 0 / 0 | correct | appropriate | 4/4 |
| SYN-012 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 2/2 |
| SYN-013 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 5/5 |
| SYN-014 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 3/3 |
| SYN-015 | valid | yes | acceptable | 1 / 0 / 0 / 1 | correct | appropriate | 4/4 |
| SYN-016 | valid | yes | acceptable | 1 / 0 / 0 / 0 | correct | appropriate | 4/4 |

## Scope

- 16 synthetic records, all used while writing the prompts and fixtures. This is a development-set check, not a held-out test.
- Reference labels have not been reviewed by a second person.
- The quote check confirms that a quote occurs in the source. It does not confirm that the quote supports the value.
- No model was called. Nothing here measures prompt effectiveness.
