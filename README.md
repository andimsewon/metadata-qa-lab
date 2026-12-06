# Metadata QA Lab

Metadata extraction and classification with source-grounding checks. The repository includes two prompt versions, 16 synthetic innovation records and a small evaluator that scores structured outputs against reference labels.

An independent demonstration of metadata-QA methods. Examples use synthetic records; internal organisational prompts and partner data are not included.

## What is checked

For each record, a prompt returns JSON with the innovation name, up to three labels from a small demonstration taxonomy, the countries of use, whether an outcome is measured, claimed or absent, a supporting quote per value, and a review flag.

```mermaid
flowchart LR
  R[Source record] --> P[Prompt version]
  P --> O[Structured output]
  O --> V{Schema, IDs, labels}
  V -- fails --> F[Kept and counted as a failure]
  V -- passes --> S[Field checks against reference]
  S --> M[Report with counts]
  F --> M
  M --> E[Error review]
  E --> P
```

The checks follow error types I found while reviewing classification prompts at work: too many or too broad labels, countries inferred from regions or taken from a funder's address, and responses cut off before the JSON closed. [docs/method.md](docs/method.md) maps each one to a prompt rule.

Example, SYN-005: a solar-powered cold room for fish traders in Rwanda. The baseline fixture tags it *Renewable energy use* plus an area name and adds a neighbouring country; the revised fixture gives *Storage and cold chain* and Rwanda. See [docs/case-studies.md](docs/case-studies.md).

## Evaluation demo

> **Run type: illustrative fixture evaluation.** The outputs were written by hand to exercise the evaluator. They are not model responses: the table shows what the evaluator detects, not that demo_v2 improves a model.

<!-- results:start -->
| Measure | Better | demo_v1 | demo_v2 | demo_v2 vs demo_v1 |
|---|---|---|---|---|
| Schema-valid outputs | higher | 14/16 (87.5%) | 16/16 (100.0%) | +12.5 pp |
| Innovation name accepted | higher | 12/16 (75.0%) | 16/16 (100.0%) | +25.0 pp |
| Use-case labels acceptable | higher | 5/15 (33.3%) | 15/15 (100.0%) | +66.7 pp |
| Country values not a named place of use | lower | 11/25 (44.0%) | 0/16 (0.0%) | -44.0 pp |
| Reference countries omitted | lower | 3/17 (17.6%) | 1/17 (5.9%) | -11.8 pp |
| Outcome type correct | higher | 11/16 (68.8%) | 15/16 (93.8%) | +25.0 pp |
| Review flag appropriate | higher | 11/16 (68.8%) | 15/16 (93.8%) | +25.0 pp |
<!-- results:end -->

Full report with provenance: [results/fixture_demo_report.md](results/fixture_demo_report.md). Definitions and denominators: [docs/evaluation.md](docs/evaluation.md).

## Quick start

Tested with Python 3.11 and 3.13. The demo needs no network access or credentials after installation.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m metadata_qa.demo
python -m pytest
```

## My contribution and context

I am an Innovation Accelerator Intern in FAO's Office of Innovation, where I work on metadata quality and classification prompts for the ATIO Knowledge Base. There I reviewed AI-generated tagging, identified recurring errors, chose prompt revisions and checked them in small staging runs with the team's developers. This repository demonstrates related methods with independently written prompts and synthetic records. It does not contain or reproduce the internal system. The code, data and fixtures here were written in December 2026 with an AI assistant. Details are in [docs/contribution.md](docs/contribution.md).

## Limitations and terms

- 16 synthetic records, all seen during development. There is no held-out test.
- Reference labels have not been reviewed by a second person.
- No model has been run yet, so there is no result on prompt effectiveness.
- Licence: not yet chosen. Until a licence file is added, no reuse rights are granted.

See [docs/limitations.md](docs/limitations.md) and [data/synthetic/README.md](data/synthetic/README.md).
