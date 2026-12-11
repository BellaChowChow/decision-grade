---
name: decision-grade
description: Audit an empirical study against its own code and data before anyone acts on it. Use when asked to review, verify, fact-check, referee or stress-test a paper, a replication package, a policy evaluation or a regression result, including work written by an AI agent. Runs four checks (claims against code, base rate and power, specification fragility, policy drift) and writes a REVIEW.md with a verdict.
---

# Decision-grade review

A study can replicate and still be unfit to act on. Replication shows the code produces the numbers. It does not show that the text describes the code, that the numbers mean what the text says, or that the question is still open. This skill runs the four checks that cover that gap.

Work through the checks in order. Write the results to `REVIEW.md`.

## What you need

- The manuscript: PDF, .tex, .md or .txt.
- The code that produced it. If there is no code, say so in the review and stop after Check 1. Nothing can be verified.
- The data, or a way to rebuild it. Check 3 needs it.

## Rules

1. Never write that a check ran unless you have its output. Paste the command and the result into the review.
2. Quote the manuscript exactly, with its page or line.
3. Cite code by file and line.
4. A pattern match is a lead. Open the file and read it before you report anything.
5. List what you could not check, and why.

## Check 1. Does the code do what the text says?

```
python3 scripts/claims_vs_code.py <manuscript> <code_dir>
```

The script lists each method or robustness check the text names and whether anything in the code looks like it. For every row marked `CLAIMED, NO CODE`:

1. Search the code by hand for other spellings and package names.
2. Look for the result in the tables and output files.
3. Read any log of how the authors answered reviewers. A sentence added in reply to a reviewer, with no code change beside it, is the pattern to look for.

Then read the tables against the code that builds them:

- Does each column come from the model its label names? Trace it to the fitted object.
- Does every number in the prose appear in a table or an output file?
- Did everything the research plan promised actually run?
- Is the treatment or sample definition read from a source file, or typed by hand?

## Check 2. Could the study have seen the effect it rules out?

A regression measures an outcome on one population. A policy reaches another, usually smaller. Find both counts:

- **Base**: what the outcome counts, for the treated group, at the policy date.
- **Affected**: how many people the policy reached, by the manuscript's own figure.

```
python3 scripts/base_rate.py --estimate <b> --se <se> --base <N> --affected <M>
```

Compare the output with the manuscript's own translation into people or dollars. If the text multiplied the estimate by the affected count instead of the base, say so and show both numbers. If the upper bound, or the smallest detectable effect, is a large share of the people reached, a "null" result cannot rule out a real effect. Report it that way.

## Check 3. Where did the headline number come from?

1. Compare the final specification with the research plan or pre-registration. List every change, and whether it was made before or after the data were seen.
2. If the headline depends on a correction (a trend, a control, a sample cut), refit it under other defensible choices. For a fitted trend, vary the window it is fit on.
3. Run the method on dates or groups where nothing happened. A method that finds effects there cannot vouch for what it finds where the policy was.
4. Look for a simpler explanation of what the correction absorbed, such as population change behind a rising job count.
5. List what else changed for the same people at the same time.

Report the range of estimates and which choices move it. `code/stress.py` and `code/popcheck.py` in this repository are a worked example on a triple-difference design.

## Check 4. Is this still the decision?

1. Name the law, rule or program the study evaluates, and the decision the study says it informs.
2. Search for changes to that law between the last period in the data and today. Use the primary source: the statute, the agency notice, the budget office score.
3. State whether the decision the study addresses is still open in the form the study describes.

## Output

Write `REVIEW.md` with:

1. **Verdict.** One of: decision-grade; pointer only (points to a question and a dataset, not usable as evidence); not usable.
2. **One section per check.** The finding, the evidence, the command and its output.
3. **What it gets right.** Where the study's conclusion agrees with independent evidence, say so.
4. **Not checked.** What you could not verify, and why.

The full question list is in `STANDARD.md` at the repository root. A worked review is in `results/apep_0815/REVIEW.md`.
