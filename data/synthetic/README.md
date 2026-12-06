# Synthetic data

## Provenance

Everything in this folder was written for this repository in December 2026 with an AI assistant. The records are original. They are not paraphrases of real or partner records. Organisation and product names are invented; any resemblance to real ones is unintended. Country and place names are real, because the task is about recognising them.

## Files

| File | Contents |
|---|---|
| `records.jsonl` | 16 source records: `record_id`, `source_text`, `provenance` ([schema](../../schemas/record.schema.json)) |
| `reference.jsonl` | Expected values and annotation notes per record ([schema](../../schemas/reference.schema.json)) |
| `demo_taxonomy.json` | Demonstration taxonomy `demo-0.1`: 6 areas, 19 narrow labels, inclusion and exclusion notes |

## Reference format

| Key | Meaning |
|---|---|
| `case_focus` | Which decision the record tests |
| `innovation_name` | Accepted names; an empty list means the correct answer is `null` |
| `use_cases.required_any` | At least one of these must be returned |
| `use_cases.acceptable` | Every returned label must be in this list |
| `use_cases.expect_empty` | The correct answer is `[]` |
| `use_cases.determinate` | `false` when the annotator could not settle the labels; excluded from the classification rate |
| `countries_of_use` | Countries the record names as places of use or pilots |
| `countries_other_roles` | Countries named in another role (funder, developer, reinsurer, origin of the idea) |
| `outcome_type` | `measured`, `claimed` or `none` |
| `needs_review` | Whether a review flag is expected |
| `notes` | The reason for the harder judgements |

## Coverage

| Decision | Records |
|---|---|
| Straightforward | SYN-001, SYN-014 |
| No place of use or user group stated | SYN-002 |
| Target or claim without measurement | SYN-001, 003, 005, 007, 008 |
| Measured result with stated conditions | SYN-004, 013, 015 |
| Category boundary | SYN-005 |
| More than one defensible label | SYN-003, 006, 010, 013, 016 |
| Organisation and innovation with similar names | SYN-007 |
| Promotional language | SYN-008 |
| Country in another role | SYN-003, 006, 013, 016 |
| Region or "worldwide" instead of countries | SYN-005, 008, 010 |
| Incomplete record | SYN-009 |
| No label fits | SYN-012 |
| Genuinely ambiguous main purpose | SYN-011 |

## Limits

- A demonstration set, not a representative sample. All 16 records were used during development.
- The reference labels have not been reviewed by a second person.
- The source texts must stay fixed while prompts are compared. Any change alters the SHA-256 hash recorded in each report.

## Terms

No licence has been chosen yet. Until a licence file is added, no reuse rights are granted.
