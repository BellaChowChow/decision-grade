#!/usr/bin/env python3
"""Check 2 of the decision-grade review: could the study have seen the effect it rules out?

Puts an estimate and its confidence interval on the population the regression
actually ran on, then restates both as a share of the people the policy reached.

    python3 base_rate.py --estimate 0.0005 --se 0.0044 --base 9419494 --affected 500000

--estimate and --se are proportional effects (0.0005 means 0.05 percent), as from a log outcome.
--base is the count the outcome measures (for example, all jobs in the treated group).
--affected is the count the policy reached (for example, people newly subject to the rule).
"""
import argparse


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--estimate", type=float, required=True)
    ap.add_argument("--se", type=float, required=True)
    ap.add_argument("--base", type=float, required=True)
    ap.add_argument("--affected", type=float, required=True)
    ap.add_argument("--z", type=float, default=1.96, help="critical value for the interval (default 1.96)")
    a = ap.parse_args()

    lo, hi = a.estimate - a.z * a.se, a.estimate + a.z * a.se
    mde = (a.z + 0.84) * a.se  # smallest true effect detected 80 percent of the time

    def row(label, effect):
        units = effect * a.base
        return f"| {label} | {effect * 100:.3f}% | {units:,.0f} | {units / a.affected * 100:.1f} per 100 |"

    print(f"Base the regression measures: {a.base:,.0f}")
    print(f"People the policy reached:    {a.affected:,.0f}\n")
    print("| | Effect | Units on the real base | As a share of people reached |")
    print("|---|---|---|---|")
    print(row("Point estimate", a.estimate))
    print(row("Lower 95% bound", lo))
    print(row("Upper 95% bound", hi))
    print(row("Smallest effect detectable at 80% power", mde))
    print(f"\nIf the text multiplied the estimate by the people reached instead, it would report {a.estimate * a.affected:,.0f}.")
    print("If the upper bound or the detectable effect is a large share of the people reached, the study cannot rule out a real effect.")


if __name__ == "__main__":
    main()
