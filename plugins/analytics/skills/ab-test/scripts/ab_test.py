#!/usr/bin/env python3
"""Size and read out conversion A/B tests. Standard library only.

Usage:
  ab_test.py size --baseline 0.04 --mde 0.20 [--alpha 0.05] [--power 0.8]
                  [--daily-visitors 600] [--variants 2] [--traffic-share 1.0]
  ab_test.py readout --a-visitors 5000 --a-conversions 200
                     --b-visitors 5000 --b-conversions 245 [--alpha 0.05]

--baseline   current conversion rate as a fraction (0.04 = 4%)
--mde        minimum detectable effect, RELATIVE (0.20 = a 20% lift, 4% -> 4.8%)
"""
import argparse
import math
import sys
from statistics import NormalDist

N = NormalDist()


def sample_size_per_variant(p1, mde_rel, alpha, power):
    p2 = p1 * (1 + mde_rel)
    if not (0 < p1 < 1 and 0 < p2 < 1):
        raise ValueError("baseline and baseline*(1+mde) must both be between 0 and 1")
    z_a = N.inv_cdf(1 - alpha / 2)
    z_b = N.inv_cdf(power)
    p_bar = (p1 + p2) / 2
    num = (z_a * math.sqrt(2 * p_bar * (1 - p_bar)) + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2
    return math.ceil(num / (p2 - p1) ** 2), p2


def check_ranges(a):
    for name in ("alpha", "power"):
        value = getattr(a, name, None)
        if value is not None and not 0 < value < 1:
            sys.exit(f"error: --{name} must be between 0 and 1, like 0.05")
    if getattr(a, "traffic_share", None) is not None and not 0 < a.traffic_share <= 1:
        sys.exit("error: --traffic-share must be above 0 and at most 1")
    if getattr(a, "daily_visitors", None) is not None and a.daily_visitors <= 0:
        sys.exit("error: --daily-visitors must be above 0")
    if getattr(a, "variants", None) is not None and a.variants < 2:
        sys.exit("error: --variants must be at least 2")


def cmd_size(a):
    try:
        n, p2 = sample_size_per_variant(a.baseline, a.mde, a.alpha, a.power)
    except ValueError as e:
        sys.exit(f"error: {e}")
    total = n * a.variants
    print(f"Baseline {a.baseline:.2%} -> target {p2:.2%} (relative lift {a.mde:.0%})")
    print(f"alpha {a.alpha}, power {a.power:.0%}, two-sided")
    print(f"Visitors needed per variant: {n:,}")
    print(f"Total visitors needed:       {total:,} across {a.variants} variants")
    print(f"Expected conversions per variant at baseline: ~{round(n * a.baseline):,}")
    if a.daily_visitors:
        per_day = a.daily_visitors * a.traffic_share
        days = math.ceil(total / per_day)
        weeks = math.ceil(days / 7)
        print(f"At {per_day:,.0f} eligible visitors/day: ~{days} days -> run {weeks} full week(s) ({weeks * 7} days)")
        if weeks * 7 > 56:
            print("WARNING: more than 8 weeks. Raise the MDE, test a bigger change, or test higher up the funnel.")


def cmd_readout(a):
    for name, v, c in (("A", a.a_visitors, a.a_conversions), ("B", a.b_visitors, a.b_conversions)):
        if v <= 0 or c < 0 or c > v:
            sys.exit(f"error: variant {name} needs visitors > 0 and 0 <= conversions <= visitors")
    p_a = a.a_conversions / a.a_visitors
    p_b = a.b_conversions / a.b_visitors
    diff = p_b - p_a
    pooled = (a.a_conversions + a.b_conversions) / (a.a_visitors + a.b_visitors)
    se_pool = math.sqrt(pooled * (1 - pooled) * (1 / a.a_visitors + 1 / a.b_visitors))
    z = diff / se_pool if se_pool > 0 else 0.0
    p_value = 2 * (1 - N.cdf(abs(z)))
    se = math.sqrt(p_a * (1 - p_a) / a.a_visitors + p_b * (1 - p_b) / a.b_visitors)
    z_crit = N.inv_cdf(1 - a.alpha / 2)
    lo, hi = diff - z_crit * se, diff + z_crit * se
    lift = diff / p_a if p_a > 0 else float("nan")

    print(f"A: {a.a_conversions:,}/{a.a_visitors:,} = {p_a:.2%}")
    print(f"B: {a.b_conversions:,}/{a.b_visitors:,} = {p_b:.2%}")
    print(f"Absolute difference: {diff:+.2%} ({(1 - a.alpha):.0%} CI {lo:+.2%} to {hi:+.2%})")
    if p_a > 0:
        print(f"Relative lift: {lift:+.1%} (approx. CI {lo / p_a:+.1%} to {hi / p_a:+.1%})")
    print(f"z = {z:.2f}, p = {p_value:.4f}")
    if min(a.a_conversions, a.b_conversions) < 30:
        print("CAUTION: fewer than 30 conversions in a variant; the normal approximation is shaky.")
    # Sample ratio mismatch: a chi-square test against the intended 50/50 split, flagged at p < 0.001.
    expected = (a.a_visitors + a.b_visitors) / 2
    chi2 = ((a.a_visitors - expected) ** 2 + (a.b_visitors - expected) ** 2) / expected
    srm_p = 2 * (1 - N.cdf(math.sqrt(chi2)))
    if srm_p < 0.001:
        print(f"CHECK: visitor split is {a.a_visitors / a.b_visitors:.3f}:1 (sample ratio mismatch p = {srm_p:.1e}). "
              "If you intended 50/50, assignment or tracking is broken; fix it before trusting the result.")
    if p_value < a.alpha:
        verdict = "B wins" if diff > 0 else "A wins (B is worse)"
        print(f"Verdict: statistically significant at alpha={a.alpha}. {verdict}.")
    else:
        print(f"Verdict: not significant at alpha={a.alpha}. The data can't distinguish A from B; the CI shows the plausible range.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("size")
    s.add_argument("--baseline", type=float, required=True)
    s.add_argument("--mde", type=float, required=True)
    s.add_argument("--alpha", type=float, default=0.05)
    s.add_argument("--power", type=float, default=0.8)
    s.add_argument("--daily-visitors", type=float)
    s.add_argument("--variants", type=int, default=2)
    s.add_argument("--traffic-share", type=float, default=1.0, help="fraction of eligible traffic in the test")
    s.set_defaults(fn=cmd_size)
    r = sub.add_parser("readout")
    r.add_argument("--a-visitors", type=int, required=True)
    r.add_argument("--a-conversions", type=int, required=True)
    r.add_argument("--b-visitors", type=int, required=True)
    r.add_argument("--b-conversions", type=int, required=True)
    r.add_argument("--alpha", type=float, default=0.05)
    r.set_defaults(fn=cmd_readout)
    a = ap.parse_args()
    check_ranges(a)
    a.fn(a)


if __name__ == "__main__":
    main()
