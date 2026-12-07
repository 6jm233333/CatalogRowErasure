"""Verify the coverage calculations against direct enumeration on small blocks."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations_with_replacement
import unittest

from catalog import (
    coverage_from_counts,
    finite_nonempty_bounds,
    marginal_bounds,
    size_log_bounds,
)


def enumerate_coverage(rows, displays, weights, allow_full_erasure):
    """Enumerate multisets of display masks and score each target directly."""
    mask_count = (1 << rows) if allow_full_erasure else (1 << rows) - 1
    masks = [frozenset(i for i in range(rows) if bits & (1 << i))
             for bits in range(mask_count)]
    by_counts = defaultdict(set)
    by_sizes = defaultdict(set)
    for sample in combinations_with_replacement(masks, displays):
        counts = tuple(sum(i in mask for mask in sample) for i in range(rows))
        intact = sum(not mask for mask in sample)
        single = sum(len(mask) == 1 for mask in sample)
        score = sum(sum(weight for i, weight in enumerate(weights)
                        if all(j not in mask for j in range(rows) if j != i))
                    for mask in sample)
        coverage = Fraction(score, displays)
        by_counts[counts].add(coverage)
        by_sizes[counts, intact, single].add(coverage)
    return by_counts, by_sizes


class CoverageTests(unittest.TestCase):

    def test_theorem_weighted_and_boundary_examples(self):
        self.assertEqual(marginal_bounds((.9, .4, .2), (.8, .15, .05)),
                         (Fraction(13, 40), Fraction(1, 2)))
        self.assertEqual(marginal_bounds((.5, .3, .2), (1, 0, 0)),
                         (Fraction(1, 2), Fraction(7, 10)))
        self.assertEqual(marginal_bounds((1, .5, .5), (1, 0, 0)),
                         (0, Fraction(1, 2)))
        self.assertEqual(marginal_bounds((0, 0, 1), (1, 0, 0)), (0, 0))

    def test_arbitrary_dependence_against_all_small_display_collections(self):
        for rows, displays, weights in ((2, 4, (3, 0)), (3, 4, (4, 1, 2)),
                                         (4, 3, (2, 2, 0, 1))):
            by_counts, _ = enumerate_coverage(rows, displays, weights, allow_full_erasure=True)
            for counts, scores in by_counts.items():
                with self.subTest(rows=rows, counts=counts, weights=weights):
                    rates = (Fraction(count, displays) for count in counts)
                    self.assertEqual(marginal_bounds(rates, weights), (min(scores), max(scores)))

    def test_finite_nonempty_and_size_logs_against_enumeration(self):
        for rows, displays, weights in ((2, 3, (1, 1)), (3, 4, (4, 1, 0)),
                                         (4, 3, (1, 2, 3, 4))):
            by_counts, by_sizes = enumerate_coverage(rows, displays, weights, allow_full_erasure=False)
            for counts, scores in by_counts.items():
                with self.subTest(counts=counts, weights=weights):
                    self.assertEqual(finite_nonempty_bounds(counts, weights, displays),
                                     (min(scores), max(scores)))
            for (counts, intact, single), scores in by_sizes.items():
                with self.subTest(counts=counts, intact=intact, single=single, weights=weights):
                    self.assertEqual(size_log_bounds(counts, weights, displays, intact, single),
                                     (min(scores), max(scores)))

    def test_exact_singleton_coverage_keeps_all_displays_in_denominator(self):
        self.assertEqual(coverage_from_counts((.6, .3, .1), 6, 2, (1, 0, 0)),
                         Fraction(13, 30))
        self.assertEqual(coverage_from_counts((0, 0), 2, 1, (1, 0)), 0)

    def test_invalid_rates_quotas_and_logs(self):
        for rates in ((1.01, 0), (float("nan"), .1), (.1,)):
            with self.subTest(rates=rates), self.assertRaises(ValueError):
                marginal_bounds(rates, (1, 1))
        with self.assertRaises(ValueError):
            coverage_from_counts((1, 1), 2, 1, (1, 1))
        with self.assertRaises(ValueError):
            finite_nonempty_bounds((2, 1), (1, 1), 2)
        with self.assertRaises(ValueError):
            size_log_bounds((2, 2, 0), (1, 1, 1), 2, 0, 1)


if __name__ == "__main__":
    unittest.main()
