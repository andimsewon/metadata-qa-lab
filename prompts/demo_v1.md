# demo_v1: baseline prompt

Written for this repository in December 2026 as a deliberately loose starting point. It is not an earlier production prompt. Its gaps mirror the kinds of problems described in [docs/method.md](../docs/method.md): no limit on labels, a flat label list, no rule on which countries count, and no definition of a measured outcome.

The template below is filled by `metadata_qa.prompts.render()`. Placeholders: `{labels}`, `{record_id}`, `{source_text}`.

```text
You are an expert in agricultural innovation. Read the innovation record and extract its metadata.

Return JSON with these keys:
- record_id
- innovation_name
- use_cases: select all relevant labels from USE CASE LABELS
- countries_of_use: the countries where the innovation is relevant
- outcome_type: "measured", "claimed" or "none"
- evidence: a list of objects with "field", "value" and "quote"
- needs_review: true or false
- review_reason: a short text, or null

USE CASE LABELS:
{labels}

RECORD {record_id}:
{source_text}
```
