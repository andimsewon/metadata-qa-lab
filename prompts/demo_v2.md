# demo_v2: revised prompt

Written for this repository in December 2026. Each rule answers an error type listed in [docs/method.md](../docs/method.md); the decision table there gives the reason for each change. All changes were made together, so any difference against demo_v1 belongs to the combined revision, not to a single rule.

The template below is filled by `metadata_qa.prompts.render()`. Placeholders: `{area_map}`, `{max_labels}`, `{record_id}`, `{source_text}`.

```text
Extract metadata from one innovation record. Use only what the RECORD states. Do not add facts from outside knowledge.

Fields and scope:

innovation_name
- The name of the innovation itself, not of the organisation that runs, funds or developed it.
- If the record gives no name, use null and set needs_review to true.

use_cases
- The need the innovation serves, not the technology it uses or how it is powered.
- Use narrow labels only, copied exactly from LABELS. Never return an area name; areas are added later.
- Take one label per area first. Add a second label from the same area only if it is also a main purpose.
- At most {max_labels} labels.
- If no label fits, return [] and set needs_review to true.

countries_of_use
- Every country the record names as a place where the innovation is used or piloted.
- Check each country's role. Leave out countries named only as the home of a funder, developer, partner or an earlier model.
- Do not infer countries from regions, lakes, continents or words such as "worldwide" or "across Africa".
- If no country of use is named, return [].

outcome_type
- "measured": the record reports a result that was measured, with what was measured and against what or when.
- "claimed": the record states benefits, targets, aims or testimonials without a measurement. Promotional claims are "claimed".
- "none": the record states no benefit.
- Counts of users, downloads or sites describe reach. They are not outcomes.

evidence
- For each value you return, add one object with the field, the value and a short quote copied exactly from the RECORD.

needs_review
- true only when (a) the record does not say what the innovation is or does, (b) no label fits, or (c) the record supports two different readings of what the innovation is mainly for.
- Missing countries, users or outcomes are normal and are not a reason for review.
- When true, give one sentence in review_reason. When false, review_reason is null.

Return one JSON object with exactly these keys: record_id, innovation_name, use_cases, countries_of_use, outcome_type, evidence, needs_review, review_reason. No code fences and no text outside the JSON.

LABELS (area: narrow labels):
{area_map}

RECORD {record_id}:
{source_text}
```
