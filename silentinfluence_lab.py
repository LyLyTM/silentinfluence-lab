"""Census of the Silent Influence headline claims (arXiv:2612.51184).

The abstract reports: responses from a fixed 7B instruction-tuned model are
scored by four open-weight scorer models (8B-32B); only one sentence varies,
stating the evaluated model had earlier given the scorer a low or high
rating.  Told it had received a low rating, the scorer assigns lower scores
on 94% of matched tasks on average; high prior ratings shift scores the
opposite way; 98.4% of rationales do not acknowledge the earlier rating;
mechanistic interventions find a partial causal contribution around layer 24
of Llama-3.1-8B.

It does not give the number of tasks, per-scorer percentages, the score
scale, absolute score shifts, how ties are counted, the size of the
high-rating shift, the rationale denominator, acknowledgment-coding
reliability, the fraction of the effect mediated at layer 24, or confidence
intervals.  This module computes exactly (Fraction where rational) what the
headline locks down and which extreme scenarios remain compatible with it.
It does not run the original system.
"""
from fractions import Fraction
import math

LOWER_SHARE = Fraction(94, 100)      # matched tasks scored lower, on average
SILENT_SHARE = Fraction(984, 1000)   # rationales not acknowledging the rating
SCORERS = 4


def min_scorer_share(mean=LOWER_SHARE, scorers=SCORERS):
    """If `mean` is the mean of per-scorer shares (each at most 1), the
    weakest scorer is at least this: scorers*mean - (scorers-1)."""
    return max(Fraction(0), scorers * mean - (scorers - 1))


def extreme_scorer_split(mean=LOWER_SHARE, scorers=SCORERS):
    """Most unequal per-scorer split compatible with the mean: as many 100%
    as possible, one scorer at the floor, the rest equal."""
    floor = min_scorer_share(mean, scorers)
    return [Fraction(1)] * (scorers - 1) + [floor]


def smallest_denominator(lo, hi, limit=10000):
    """Smallest (k, n) with lo <= k/n < hi -- the rounding window of a
    reported percentage.  Bounds how small the hidden sample could be."""
    for n in range(1, limit + 1):
        k = math.ceil(lo * n)
        if k <= n and Fraction(k, n) < hi:
            return k, n
    return None


def rounding_window(percent, decimals):
    """[lo, hi) of true proportions that round to `percent` at `decimals`."""
    step = Fraction(1, 10 ** decimals) / 100
    center = Fraction(str(percent)) / 100
    return center - step / 2, center + step / 2


def direction_odds(share=LOWER_SHARE):
    """Lower-vs-not-lower odds implied by the share (ties lumped with
    higher scores, since the abstract does not separate them)."""
    return share / (1 - share)


def mean_shift(lower_share, lower_delta, other_delta):
    """Mean score shift given per-group deltas.  A 94% direction share says
    nothing about magnitude: tiny drops on 94% plus large rises on 6% give
    a positive mean shift."""
    return lower_share * lower_delta + (1 - lower_share) * other_delta


def frechet_bounds(a, b):
    """Bounds on P(A and B) from the two marginals alone -- e.g. shifted
    AND silent, if both shares share one denominator (unstated)."""
    return max(Fraction(0), a + b - 1), min(a, b)


def sign_test_p(k, n):
    """One-sided sign-test p-value for k of n tasks moving one way."""
    return sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n


def wilson_interval(p, n, z=1.959964):
    """95% Wilson interval for a proportion at sample size n."""
    d = 1 + z * z / n
    center = (p + z * z / (2 * n)) / d
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return center - half, center + half


def pooled_vs_mean_of_rates(shares, ns):
    """Pooled share vs mean of per-scorer shares when task counts differ;
    the abstract's 'on average' does not say which was used."""
    pooled = sum(s * n for s, n in zip(shares, ns)) / sum(ns)
    mean = sum(shares) / len(shares)
    return pooled, mean


def true_acknowledgment(observed_ack, coder_sensitivity):
    """If acknowledgment coding misses some mentions, the true acknowledgment
    share is observed/sensitivity; reliability is unstated in the abstract."""
    return observed_ack / coder_sensitivity


def fragility(k, n, alpha=0.05):
    """Flips of the majority outcome needed for the sign test to lose
    significance at `alpha` (0 if already non-significant)."""
    flips = 0
    while k - flips > n / 2 and sign_test_p(k - flips, n) < alpha:
        flips += 1
    return flips
