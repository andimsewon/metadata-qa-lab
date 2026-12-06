# Limitations

## What the results can and cannot show

- **No model has been run.** Both output sets are hand-written fixtures. The fixture comparison shows that the evaluator detects the errors it was built for. It says nothing about how a model would respond to either prompt.
- **The v2 fixtures were written knowing the v2 rules.** Their near-clean results are by construction. The three remaining v2 errors (over-abstention on SYN-002, the omitted country on SYN-015, the overstated outcome on SYN-010) were added to show how such errors are reported, not to estimate how often they occur.
- **Small development set.** 16 records, all seen while writing the prompts, references and fixtures. There is no held-out split, and no statistical test would be meaningful at this size.
- **Unreviewed reference labels.** The references were written for this demonstration with an AI assistant and have not been reviewed by a second person. Other annotators could disagree, especially on outcome types and acceptable labels.

## Method limits

- Matching is exact after lower-casing and whitespace normalisation. Spelling variants of names or countries count as wrong unless the reference lists them.
- The quote check is structural. A quote can occur in the record and still not support the value it is attached to (SYN-010 in [case-studies.md](case-studies.md)).
- Countries are judged against annotated lists, not a gazetteer. A country that the annotator did not list counts as "not named".
- Only four content fields are assessed. Summaries, user groups and other free-text fields would need claim-level review, which is not implemented.
- The two prompts differ in many rules at once. Any difference between them belongs to the combined revision.

## Gaps in the historical record

- The FAO staging runs used internal records and are not reproducible here. Their results are described only in general terms and are labelled as reported.
- There is no saved baseline evaluation from before the FAO changes, so no historical improvement figure is given.
- Problems outside the prompts at FAO (repeated parent terms after saving, failed calls skipping later steps) were reported to the developers. Their status is not covered here.

## Terms

No licence has been chosen yet. Until a licence file is added, no reuse rights are granted for the code or the synthetic data.
