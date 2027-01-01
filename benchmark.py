"""Print the census tables for the Silent Influence headline."""
from fractions import Fraction

import silentinfluence_lab as lab


def pct(x):
    return f"{float(x) * 100:.2f}%"


print("== Per-scorer split compatible with mean 94% over 4 scorers ==")
print("uniform:        ", [pct(lab.LOWER_SHARE)] * 4)
print("most unequal:   ", [pct(s) for s in lab.extreme_scorer_split()])
print("weakest scorer floor:", pct(lab.min_scorer_share()))

print("\n== Smallest denominators behind the rounded percentages ==")
for label, dec in (("94", 0), ("98.4", 1)):
    lo, hi = lab.rounding_window(label, dec)
    k, n = lab.smallest_denominator(lo, hi)
    print(f"{label}% could be {k}/{n} = {pct(Fraction(k, n))}")

print("\n== Direction share is not magnitude (94% lower) ==")
for drop, rise in (("-0.01", "1"), ("-0.1", "1"), ("-1", "1"), ("-1", "0.1")):
    shift = lab.mean_shift(lab.LOWER_SHARE, Fraction(drop), Fraction(rise))
    print(f"drop {drop} on 94%, rise {rise} on 6% -> mean shift {float(shift):+.4f}")

print("\n== Shifted AND silent (Frechet bounds, shared denominator) ==")
lo, hi = lab.frechet_bounds(lab.LOWER_SHARE, lab.SILENT_SHARE)
print(f"between {pct(lo)} and {pct(hi)} of tasks")

print("\n== Uncertainty vs hidden n ==")
for n in (17, 50, 100, 500):
    k = round(0.94 * n)
    lo, hi = lab.wilson_interval(0.94, n)
    print(f"94% at n={n}: Wilson95 [{lo:.3f}, {hi:.3f}], "
          f"sign p({k}/{n})={lab.sign_test_p(k, n):.3g}, fragility={lab.fragility(k, n)}")
for n in (61, 125, 250, 1000):
    lo, hi = lab.wilson_interval(0.984, n)
    print(f"98.4% silent at n={n}: Wilson95 [{lo:.3f}, {hi:.3f}]")

print("\n== Pooled vs mean-of-rates (weak scorer carries most tasks) ==")
shares = [Fraction(1), Fraction(1), Fraction(1), Fraction(19, 25)]
pooled, mean = lab.pooled_vs_mean_of_rates(shares, [10, 10, 10, 100])
print(f"mean-of-rates {pct(mean)}, pooled {pct(pooled)}")
