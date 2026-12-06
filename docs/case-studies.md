# Case studies

Five cases from the demonstration set. **Evidence label for every case: synthetic fixture.** The source records are synthetic, and both outputs were written by hand to show what the evaluator detects; neither is a model response. Cases from the FAO work are not shown because the records and outputs are internal.

Only the fields that matter for each case are shown. Full outputs are in [examples/outputs/](../examples/outputs/), and every assessment below comes from [results/fixture_demo_report.md](../results/fixture_demo_report.md).

## 1. A target reported as a result (SYN-003)

**Source.** "CanopyPay pays cocoa farmers in Ghana for each shade tree that is still alive two years after planting. Payments are sent by mobile money. The scheme is funded by a foundation based in the Netherlands and aims to raise farm incomes by 30 percent within five years."

| | demo_v1 fixture | demo_v2 fixture |
|---|---|---|
| `outcome_type` | `measured` | `claimed` |
| `countries_of_use` | Ghana, Netherlands | Ghana |
| `use_cases` | Land and forest restoration, Digital payments, Credit and savings | Land and forest restoration, Digital payments |

**Issue.** "Aims to raise farm incomes by 30 percent" is a target. The number made it look measured. The Netherlands is the funder's home, not a place of use. Nothing in the text concerns credit.

**Prompt change.** Definitions of `measured` and `claimed`; check each country's role.

**Assessment.** v1: outcome overstated, one wrong-role country, labels not acceptable. v2: all three fields match the reference. The reference accepts Digital payments as an alternative because the payment channel is stated.

## 2. Need versus technology (SYN-005)

**Source.** "Kivu Cool Hub rents space in solar-powered walk-in cold rooms to fish traders at two landing sites on Lake Kivu in Rwanda. [...] Solar panels run the compressors, so the rooms work without grid power. Traders say they throw away less fish."

| | demo_v1 fixture | demo_v2 fixture |
|---|---|---|
| `use_cases` | Renewable energy use, Storage and cold chain, Post-harvest and markets | Storage and cold chain |
| `countries_of_use` | Rwanda, Democratic Republic of the Congo | Rwanda |

**Issue.** Solar power is how the rooms work; the need served is keeping fish cold. "Post-harvest and markets" is an area, not a label. Lake Kivu borders another country, but the record names only Rwanda.

**Prompt change.** "The need served, not the technology or how it is powered"; narrow labels only; no countries inferred from lakes or regions.

**Assessment.** v1: labels not acceptable (one outside the acceptable set, one area label); one country not named in the source. v2: matches the reference.

## 3. No label fits (SYN-012)

**Source.** "HourTrac lets farmers in Kaduna State, Nigeria book a tractor and driver by the hour through village agents. Each agent's phone logs the hours worked on every farm."

| | demo_v1 fixture | demo_v2 fixture |
|---|---|---|
| `use_cases` | Digital payments, Market linkage | `[]` |
| `needs_review` | `false` | `true`: "No label in the taxonomy covers tractor hire." |

**Issue.** The demonstration taxonomy has no mechanisation label. v1 picks the nearest-sounding labels; the record never mentions payments or buyers.

**Prompt change.** If no label fits, return `[]` and flag review.

**Assessment.** v1: labels not acceptable, review flag overconfident. v2: acceptable empty list, review flag appropriate. Country (Nigeria) correct in both.

## 4. A new failure: over-abstaining (SYN-002)

**Source.** "DripCheck is a soil moisture kit built from off-the-shelf parts. Two probes measure moisture at 10 cm and 30 cm, and a green light shows when the soil is dry enough to water. Parts cost less than USD 15 per kit."

| | demo_v1 fixture | demo_v2 fixture |
|---|---|---|
| `countries_of_use` | Kenya | `[]` |
| `outcome_type` | `claimed` | `none` |
| `needs_review` | `false` | `true`: "The record does not say where the kit is used or by whom." |

**Issue.** v1 invents a country and reads low cost as a benefit claim. v2 fixes both but flags review only because place and users are missing. The record is simply silent, which is not a reason for review.

**Relevant rule.** demo_v2 already says "Missing countries, users or outcomes are normal and are not a reason for review." This fixture shows the kind of over-application a stricter evidence rule can cause; at work, a developer raised the same trade-off when evidence-only rules left fields empty.

**Assessment.** v2: review flag over-abstaining. All values correct.

## 5. Errors that remain (SYN-015 and SYN-010)

**SYN-015 source (last sentence).** "In 2025 the programme started in two districts of Honduras."

- demo_v1 fixture: the response is cut off before the JSON closes, so it is unparseable and counts as a failure for every per-record measure, including two omitted countries.
- demo_v2 fixture: valid, but lists only Guatemala. Honduras, named last, is **omitted**.

**SYN-010 source.** "PestPics is a free, open-source photo guide to 60 common pests of vegetables. It has been downloaded in more than 40 countries worldwide. Extension officers in Nepal field-tested the guide with farmer groups in 2024."

- demo_v1 fixture: adds India and Bangladesh from "worldwide".
- demo_v2 fixture: lists only Nepal, but gives `outcome_type: measured` with the quote "downloaded in more than 40 countries worldwide". A download count describes reach, not a benefit, so the outcome is **overstated** even though demo_v2 says so explicitly.

**Assessment.** These are the two remaining errors in the v2 fixtures besides case 4. The quote check passes for SYN-010 because the quote does occur in the record; it cannot tell that the quote does not support the value.
