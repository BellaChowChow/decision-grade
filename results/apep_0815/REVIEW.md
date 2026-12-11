# Review: apep_0815

**Paper:** "The Compliance Gap: SNAP Work Requirements for Older Adults Create Benefit Cuts, Not Jobs"
**Source:** Project APE, Social Catalyst Lab, University of Zurich. https://github.com/SocialCatalystLab/ape-papers/tree/main/apep_0815/v1
**Authoring model:** claude-opus-4-6 (metadata.json). Run time 2,314 seconds; review phase 230 seconds (timing.json). Published 2026-03-23.
**Reviewed:** 2026-10-07 against Decision-Grade v0.1 (STANDARD.md).
**Verdict:** Pointer only. Fails question 7 (claimed analyses absent from code), which caps the verdict.

## Reproduction

Data rebuilt from Census LEHD bulk QWI files (release last modified 2026-08-06), because the Census API now requires a key. The paper's code pulled the same series through the API in March 2026. Small differences come from QWI revisions.

| Estimate | Paper | This review |
|---|---|---|
| Naive DDD, log employment | 0.0391 (0.0133) | 0.0397 (0.0131) |
| De-trended DDD, log employment | 0.0005 (0.0044) | 0.0009 (0.0044) |
| Pre-trend slope per quarter | 0.0026 (0.0011) | 0.0029 (0.0010) |
| All states, naive | 0.0145 (0.0129) | 0.0150 (0.0128) |

Sample note: the closest match includes DC and drops Alaska, which has no QWI rows for 2018 onward in the current release. The paper's footnote says DC dropped. Source: `results/apep_0815/replicate_output.txt`.

## Findings by question

### Q1. Live decision: FAIL
The paper's policy discussion is built on the Fiscal Responsibility Act's October 1, 2030 sunset. The reconciliation law signed July 4, 2025 (H.R. 1) changed the ABAWD time limit to cover ages 18 to 64, limited the parent exemption to children under 14, removed the FRA exemptions for veterans, people experiencing homelessness and former foster youth, and limited waivers to areas with unemployment above 10 percent. States began enforcing the new rules in late 2025, on schedules that varied by state. The paper (March 2026) does not mention the 2025 law.
Sources: Ballotpedia News, July 16, 2025; Axios, October 30, 2025.

### Q2. Measure: FAIL
The outcome is log beginning-of-quarter private-sector job counts for the whole 45 to 54 age bin. Counts move with population. From 2020 to 2024 the log ratio of 45-54 to 55-64 job counts rose 1.23 points a year faster in enforcing states; the same ratio for civilian population rose 1.01 points a year faster (about 82 percent). On jobs per resident, the naive DDD (annual, Q3, 2020-2024) falls from 0.0305 (0.0100) to 0.0051 (0.0059).
Caveat: QWI counts jobs by workplace state; population estimates are by residence.
Source: `code/popcheck.py`, `results/apep_0815/popcheck_output.txt`.

### Q3. Power in decision units: FAIL
Base: 9,419,494 private-sector jobs held by 45-54-year-olds in the 18 enforcing states, 2023 Q2.
- Paper's point estimate 0.0005 implies about 4,700 jobs. The paper reports "approximately 250 jobs," which equals 0.0005 times its 500,000 affected-population figure.
- Upper 95 percent bound 0.0091 implies about 86,000 jobs: 17.2 per 100 of the paper's 500,000 affected people.
- Minimum detectable effect at 80 percent power (2.8 SE) implies about 116,000 jobs: 23.2 per 100.
The paper calls the null "precisely zero" and "well-powered" and summarizes it as about 1 job per 1,000 affected.
Source: `results/apep_0815/stress_output.txt`, section G.

### Q4. Concurrent changes: FAIL
- The FFCRA suspension of the ABAWD time limit ended June 30, 2023; countable months began July 1, 2023 (FNS). The paper's post period starts 2023 Q3 and describes 45-49-year-olds as "always subject." In enforcing states they were re-exposed in the same quarter.
- The FRA's new exemptions took effect September 1, 2023, the same month as the first age step (P.L. 118-5, sec. 311). The veteran and homelessness exemptions apply at every ABAWD age, so they reach the treated 45-54 cells in enforcing states. The former-foster-youth exemption covers only ages 24 and under and does not. CBO projected the FRA's SNAP changes would raise participation on net by about 78,000 (reported by The American Prospect, June 1, 2023).
- Note: the same design on 35-44 vs 55-64 (an age group affected by the suspension ending but not by the age change) finds nothing: -0.0024 (0.0120). This is consistent with the outcome being too coarse to see either change.

### Q5. Placebos: FAIL
The paper's de-trended estimator, run on pre-policy data only with fake start dates 2020 Q1 to 2022 Q4, returns statistically significant estimates at 8 of 12 dates, ranging from -0.0059 to +0.0096. The window includes pandemic quarters.
Placebo age groups (55-64 vs 65+, no one subject to the rule): naive -0.0011 (0.0095), de-trended 0.0077 (0.0061).
Source: `results/apep_0815/stress_output.txt`, sections B and D.

### Q6. Pre-specification: FAIL
`research_plan.md` lists the naive DDD as the primary specification, predicts a "Small positive employment effect that is far smaller than the SNAP participation decline" (that is, the compliance gap the paper reports), and includes no trend correction. The plan anticipated the conclusion; the specification that delivered it came later. The de-trended specification was added after the event study showed a pre-trend and is labeled "preferred." The title changed from a question to an assertion.

### Q7. Code matches text: FAIL (disqualifying)
- Wild cluster bootstrap: claimed in the paper ("results are qualitatively similar with wild cluster bootstrap"). Not in any script.
- Rambachan-Roth sensitivity with M-bar = 0.001: claimed. Not in any script. `lessons.md` records "Added Rambachan-Roth bounds reference" under review feedback adopted.
- Table 2, column 5 is labeled "De-trended" log earnings with the trend row marked "Yes." `05_tables.R` fills it from `m4_earn`, the naive model. The true de-trended earnings estimate in this review is -0.0036 (0.0043).
- Planned robustness checks not run: alternative control group (35-44), industry heterogeneity, placebo age group (25-34 vs 35-44). The planned USDA first-stage data were not used.
- Treatment assignment: the enforcement list is hand-typed in `01_fetch_data.R` with the comment "~18 states" and no source file. Not independently verified in this review.
- Citations: Deshpande and Li (2019) studies Social Security field-office closures; the paper cites it for the effect of removing work requirements from disability insurance. The CBPP piece cited for basic ABAWD rules (rosenbaum2019snap) is about broad-based categorical eligibility. Harris (2021) is cited with year 2023 in the key; its characterization was not checked.
- Minor: the event-study code comment says the omitted period is 2023 Q2, but `rel_qtr = qtr_num - 22` makes the omitted period 2023 Q1.

### Q8. Alternative choices: FAIL
Trend fit only on 2018-2019: +0.0241 (0.0095). Trend fit on all pre-policy quarters: +0.0008 (0.0046). Trend fit on 2021 Q1-2023 Q2: -0.0066 (0.0024). Sign and significance flip.
Source: `results/apep_0815/stress_output.txt`, section C.

### Q9. Disclosure: PASS, with a gap
Fully disclosed as autonomous, with code, plans and AI reviews posted. This is what made the review possible. The project homepage warns: "Expect bugs, errors, hallucinations, and trashable papers," and says the papers "should not be used for evidence-based policy making." The paper PDF carries no such warning.

## What the paper gets right
Its direction matches Gray, Leive, Prager, Pukelis and Zaki (2023, AEJ: Economic Policy 15(1): 306-41): work requirements reduced participation by 53 percent among adults subject to them, with no effect on employment.

## What the AI reviewers caught and missed
The posted reviews flagged age-bin dilution, the reliance on a single de-trended specification, and (advisor_code_1) whether the null was "well-powered" or "merely a reflection of small treatment intensity." One review called the result "well-powered (CI excludes >0.9%)." The Grok review flagged an earlier draft's "500 jobs" back-of-envelope as ignoring uncertainty; no review checked the base it was multiplied by. None flagged the 2025 law, the end of the pandemic suspension, the population trend, the missing code for claimed checks, or the mislabeled column.

## Sources for non-computed facts

- APE project homepage (1,000 papers January-April 2026; production pause; reader warning; Verifying the Verifiers): https://ape.socialcatalystlab.org
- APE repository and paper package: https://github.com/SocialCatalystLab/ape-papers
- FFCRA suspension end (June 30, 2023) and countable months from July 1, 2023: FNS, ABAWD public health emergency joint letter, https://fns-prod.azureedge.us/snap-et/abawd-phe-joint-letter
- Fiscal Responsibility Act text, sec. 311: https://www.govinfo.gov/content/pkg/PLAW-118publ5/html/PLAW-118publ5.htm
- CBO projection of +78,000 SNAP participants in an average month, as reported: The American Prospect, June 1, 2023, https://prospect.org/economy/2023-06-01-cbo-claim-snap-work-requirements-highly-suspect/
- 2025 reconciliation law SNAP changes: Ballotpedia News, July 16, 2025, https://news.ballotpedia.org/2025/07/16/budget-reconciliation-bill-changes-snap-and-medicaid-work-requirements/ ; Axios, October 30, 2025, https://www.axios.com/2025/10/30/shutdown-trump-snap-work-requirements
- Gray, Leive, Prager, Pukelis and Zaki (2023), AEJ: Economic Policy 15(1): 306-41, https://www.aeaweb.org/doi/10.1257/pol.20200561
- Deshpande and Li (2019), AEJ: Economic Policy 11(4): 213-48, https://www.aeaweb.org/doi/10.1257/pol.20180076

An independent fact-check of the essay draft was run before publication; its corrections are applied here and in the essay.
