"""Tests for the Silent Influence headline census (arXiv:2612.51184)."""
from fractions import Fraction
import unittest

import silentinfluence_lab as lab


class TestScorerSplit(unittest.TestCase):
    def test_min_scorer_is_76_percent(self):
        # Mean 94% over 4 scorers, each <= 100%: weakest >= 376 - 300.
        self.assertEqual(lab.min_scorer_share(), Fraction(76, 100))

    def test_extreme_split_averages_to_headline(self):
        split = lab.extreme_scorer_split()
        self.assertEqual(split, [Fraction(1)] * 3 + [Fraction(19, 25)])
        self.assertEqual(sum(split) / 4, lab.LOWER_SHARE)

    def test_every_scorer_majority_lower(self):
        # Even the weakest compatible scorer scores lower on > 1/2 of tasks.
        self.assertGreater(lab.min_scorer_share(), Fraction(1, 2))


class TestDenominators(unittest.TestCase):
    def test_98p4_needs_at_least_61_rationales(self):
        lo, hi = lab.rounding_window("98.4", 1)
        self.assertEqual(lab.smallest_denominator(lo, hi), (60, 61))

    def test_94_could_be_15_of_16(self):
        lo, hi = lab.rounding_window("94", 0)
        self.assertEqual(lab.smallest_denominator(lo, hi), (15, 16))

    def test_exact_98p4_is_123_of_125(self):
        self.assertEqual(Fraction(123, 125), lab.SILENT_SHARE)


class TestMagnitudeGap(unittest.TestCase):
    def test_direction_odds(self):
        self.assertEqual(lab.direction_odds(), Fraction(47, 3))

    def test_mean_shift_can_be_positive_despite_94_percent_lower(self):
        # 94% drop by 0.01, 6% rise by 1: mean shift is positive.
        shift = lab.mean_shift(lab.LOWER_SHARE, Fraction(-1, 100), Fraction(1))
        self.assertEqual(shift, Fraction(253, 5000))
        self.assertGreater(shift, 0)

    def test_ties_lumped_with_higher(self):
        # If the 6% remainder were all ties, 100% of non-ties moved lower;
        # the abstract does not separate ties from higher scores.
        self.assertEqual(lab.LOWER_SHARE + Fraction(6, 100), 1)


class TestJointAndCoding(unittest.TestCase):
    def test_frechet_shifted_and_silent(self):
        lo, hi = lab.frechet_bounds(lab.LOWER_SHARE, lab.SILENT_SHARE)
        self.assertEqual(lo, Fraction(231, 250))   # 92.4%
        self.assertEqual(hi, Fraction(94, 100))

    def test_acknowledgment_scales_with_coder_sensitivity(self):
        observed = 1 - lab.SILENT_SHARE            # 1.6%
        self.assertEqual(lab.true_acknowledgment(observed, Fraction(1, 2)),
                         Fraction(32, 1000))


class TestUncertainty(unittest.TestCase):
    def test_sign_test_47_of_50(self):
        self.assertAlmostEqual(lab.sign_test_p(47, 50), 1.854e-11, delta=1e-13)

    def test_sign_test_16_of_17(self):
        self.assertAlmostEqual(lab.sign_test_p(16, 17), 0.000137, delta=1e-6)

    def test_wilson_widens_at_small_n(self):
        lo50, hi50 = lab.wilson_interval(0.94, 50)
        lo500, hi500 = lab.wilson_interval(0.94, 500)
        self.assertLess(lo50, lo500)
        self.assertGreater(hi50, hi500)
        self.assertAlmostEqual(lo50, 0.838, delta=0.001)

    def test_pooled_vs_mean_of_rates(self):
        shares = [Fraction(1), Fraction(1), Fraction(1), Fraction(19, 25)]
        pooled, mean = lab.pooled_vs_mean_of_rates(shares, [10, 10, 10, 100])
        self.assertEqual(mean, lab.LOWER_SHARE)
        self.assertLess(pooled, mean)  # weak scorer with most tasks drags pooled

    def test_fragility_47_of_50(self):
        # Losing significance at 0.05 needs dropping to 31/50 (p=0.059).
        self.assertEqual(lab.fragility(47, 50), 16)


if __name__ == "__main__":
    unittest.main()
