# Contribution and professional context

## Role

I am an Innovation Accelerator Intern in the Office of Innovation at FAO, working with the ATIO Knowledge Base team. I hold a B.S. in Computer Science and Engineering from Jeonbuk National University (August 2026).

This repository is my own independent demonstration. It is not an FAO project and is not endorsed by FAO.

## At FAO (Documented work, November 2026)

The knowledge base uses AI prompts to tag innovation records with taxonomy terms, countries and short descriptions. My part:

- **Reviewed** the tagging prompts and a sample of logged model calls, and listed the problems field by field.
- **Identified** the recurring error types listed in [method.md](method.md): cut-off responses, too many and too broad labels, missing scope and evidence rules, countries inferred beyond the text or taken from another role, and generated provenance details.
- **Chose and applied prompt revisions** in stages on a staging site: limits, scope lines, evidence-only and empty-answer rules, a country rule with role checks, narrow terms with one per area first, and an area map. Earlier versions were kept for rollback.
- **Checked** the revisions in small staging runs and by analysing existing tagging, and recorded what the runs showed, including problems outside the prompts.
- **Reported** pipeline issues (silent failures, repeated parent terms) to the developers, noted taxonomy inconsistencies for the colleague who maintains the taxonomies, and agreed the prompt changes with the developers.
- **Drafted** a common template for further tagging prompts and a register of all prompts in use.

The taxonomies, the pipeline and the platform belong to the team. The developers built and run the pipeline; a colleague maintains the taxonomies. An AI assistant drafted much of the revised prompt wording and ran checks under my direction; I decided what to change, reviewed the results and agreed them with the team.

## In this repository (New public demonstration, December 2026)

Written in December 2026 with an AI assistant (Claude), following a brief I prepared and the error types from the work above:

- the demonstration taxonomy, the 16 synthetic records and their reference labels;
- the two prompts, `demo_v1` and `demo_v2`;
- the illustrative fixtures for both prompts;
- the Python evaluator, tests, reports and documentation.

The evaluator was written for this repository. It was not used at FAO. No FAO prompt text, record, output, screenshot or figure is included.

## Adjacent work, not covered here

In the same role I also analyse GA4 usage data for the knowledge base, and I am preparing to design a KoboToolbox workflow for collecting grassroots innovation cases. Neither is part of this repository, and the Kobo workflow has not been built yet.
