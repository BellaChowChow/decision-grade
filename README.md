# decision-grade

Open tests of analysis that someone might act on, written by people, models or both. Each review checks one piece of work against [Decision-Grade v0.1](STANDARD.md) and publishes the code, data and results so anyone can rerun or dispute it.

Companion repository to the essay *The 38-Minute Study*.

## Reviews

| ID | Work reviewed | Verdict | Essay |
|---|---|---|---|
| apep_0815 | Project APE, "The Compliance Gap: SNAP Work Requirements for Older Adults Create Benefit Cuts, Not Jobs" (AI-written, March 2026) | Pointer only | The 38-Minute Study |

## Rerun apep_0815

Requires Python 3 with pandas, numpy and matplotlib. No API key.

```
sh code/fetch_data.sh          # optional: ~235 MB of Census bulk files; the derived panel is already in data/
python3 code/build_panel.py    # only if you ran fetch_data.sh
python3 code/replicate.py      # reproduces the paper's main estimates
python3 code/stress.py         # stress tests; writes results/apep_0815/stress_results.json
python3 code/popcheck.py       # population check
python3 code/charts.py         # charts for the essay
```

Run from the repository root. Outputs from the October 7, 2026 run are in `results/apep_0815/`. Census revises QWI each release, so later pulls will move the third decimal.

## Use it as a Claude Code skill

The four checks are packaged as a skill in `.claude/skills/decision-grade/`. Open this repository in Claude Code and ask it to run a decision-grade review of a paper and its code, or copy that folder into your own project's `.claude/skills/`.

The two helper scripts also run on their own, with Python 3 and no packages (reading a PDF needs pdfplumber):

```
python3 .claude/skills/decision-grade/scripts/claims_vs_code.py paper.pdf code/
python3 .claude/skills/decision-grade/scripts/base_rate.py --estimate 0.0005 --se 0.0044 --base 9419494 --affected 500000
```

On apep_0815 the first flags the wild cluster bootstrap and the Rambachan-Roth analysis as named in the text with no code behind them. The second turns the paper's "approximately 250 jobs" into about 4,700 on the real base, with an upper bound of about 86,000.

## Method notes

The paper's triple difference uses state-by-age, age-by-quarter and state-by-quarter fixed effects with two age groups. That is numerically identical to a two-way fixed-effects regression of the within-state-quarter age gap in log employment on Post x Enforce, with state and quarter fixed effects. `code/ddd.py` uses the gap form. Standard errors are clustered by state with the small-sample adjustment G/(G-1) x (N-1)/(N-K), counting regressors not nested in the clusters; on the main estimates they come within 0.0002 of the standard errors the paper reports from fixest.

## Data

- `data/qwi_state_age_panel.csv`: Census LEHD Quarterly Workforce Indicators, state by age group by quarter, 2016-2025, all industries, private ownership, both sexes. Built by `code/build_panel.py`.
- `data/popest.csv`: Census civilian population by state and single year of age, July 1 2020-2024 (SC-EST2024-AGESEX-CIV).

## Corrections

Found an error? Open an issue with the line of code or the number. Corrections are logged here and at the top of the essay.
