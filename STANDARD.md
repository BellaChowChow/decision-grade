# Decision-Grade v0.1

A test for any analysis someone might act on, written by a person, a model, or both. It asks whether you should move money or policy on the result, not whether the work is publishable.

Version 0.1, October 7, 2026. Revised in public when a review shows a question is missing or wrong.

## The questions

**1. Is it still the live decision?**
Name the decision the analysis claims to inform and check its status on the day you read it. Laws, rules and budgets move faster than papers.
*Fails when:* the policy studied has been replaced or rewritten and the analysis does not say so.

**2. Does the measure capture the people the decision affects?**
Check the unit. Counts move with population; rates move with behavior. Check that the outcome group is the affected group, or say how much of it is.
*Fails when:* the outcome is dominated by people the policy never touched, or a trend in the outcome is explained by something the measure picks up by construction (population, prices, coverage).

**3. Could the study have seen the effect it rules out?**
Convert the confidence interval and the minimum detectable effect into decision units: people, jobs, dollars. Compare them to the plausible range of effects.
*Fails when:* the interval includes effects large enough to change the decision, yet the text calls the result "precise" or "well-powered."

**4. What else changed at the same time, for the same people?**
List every rule change, program change and shock that hits the treated group in the treatment window.
*Fails when:* a concurrent change lands on the same group, place and dates and the design cannot separate it.

**5. Does the method find nothing where nothing happened?**
Run the estimator on fake dates before the policy and on groups the policy never touched.
*Fails when:* placebos produce "significant" effects at a rate well above the nominal 5 percent.

**6. Was the headline choice made before or after seeing the data?**
Compare the pre-analysis plan to the reported specification.
*Fails when:* the preferred specification was added after the first result came in and the text does not show how the answer moves across reasonable alternatives.

**7. Does the code do what the text says?**
Every robustness check described in the text exists in the code. Every table label matches the model that produced it. Every input that drives treatment assignment has a source file. Every citation says what it is cited for.
*Fails when:* any claimed analysis is absent from the code. This one is disqualifying on its own.

**8. Does the result survive reasonable alternative choices?**
Vary the choices that a careful analyst could have made differently: windows, controls, comparison groups, functional form.
*Fails when:* reasonable choices flip the sign or the significance.

**9. Who made it, with what, and what did a person check?**
Disclosure of tools, models and human review.
*Fails when:* the reader cannot tell what was checked by a person.

## Verdicts

| Verdict | Meaning |
|---|---|
| Decision-grade | Act on it, with the stated limits. |
| Usable with limits | Act on it only for the narrower claim the evidence supports; the limits are stated. |
| Pointer only | Useful for finding the question, data or method. Not evidence. |
| Do not use | Misleading as written. |

A failure on question 7 caps the verdict at "Pointer only."
