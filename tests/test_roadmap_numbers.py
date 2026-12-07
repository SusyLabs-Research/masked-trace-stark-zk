"""Tests for the numbers PAPER.md derives that are not already tested in the artifact repository.

Run: python3 -m unittest discover -s tests -v
"""

import unittest
from fractions import Fraction

GOLDILOCKS_P = 2 ** 64 - 2 ** 32 + 1


def reduction_tv_distance(n_bits, p):
    """Exact total-variation distance between (uniform n_bits-bit integer mod p) and uniform on Z_p.

    With N = 2^n_bits = q*p + k (0 <= k < p), k residues have q+1 preimages and p-k have q.
    TV = k*(p-k) / (N*p)."""
    n = 2 ** n_bits
    q, k = divmod(n, p)
    heavy = Fraction(q + 1, n) - Fraction(1, p)
    light = Fraction(1, p) - Fraction(q, n)
    tv = (k * heavy + (p - k) * light) / 2
    assert tv == Fraction(k * (p - k), n * p)
    return tv


def brute_force_tv(n_bits, p):
    counts = [0] * p
    for x in range(2 ** n_bits):
        counts[x % p] += 1
    n = 2 ** n_bits
    return sum(abs(Fraction(c, n) - Fraction(1, p)) for c in counts) / 2


class SamplerBias(unittest.TestCase):
    """Section 3 'The sampler and its bias' and Section 4.2 L2 (3)."""

    def test_closed_form_matches_brute_force_on_small_analogues(self):
        # Same shape as Goldilocks (2^n - 2^(n/2) + 1) at sizes that can be enumerated.
        for n in (8, 12, 16):
            p = 2 ** n - 2 ** (n // 2) + 1
            self.assertEqual(reduction_tv_distance(n, p), brute_force_tv(n, p))

    def test_goldilocks_bias_is_about_2_to_minus_32(self):
        tv = reduction_tv_distance(64, GOLDILOCKS_P)
        self.assertGreater(tv, 0)  # so "statistical distance zero" is not literally true
        ratio = float(tv * 2 ** 32)
        self.assertAlmostEqual(ratio, 1.0, places=8)

    def test_epsilon_terms_for_opening_and_transfer(self):
        tv = reduction_tv_distance(64, GOLDILOCKS_P)
        opening = 62 * 12 * tv  # 62 masked rows x 12 columns, union bound
        transfer = 62 * 62 * tv  # 62 masked rows x 62 columns
        self.assertAlmostEqual(float(opening) / (744 * 2.0 ** -32), 1.0, places=8)
        self.assertAlmostEqual(float(transfer) / (3844 * 2.0 ** -32), 1.0, places=8)
        self.assertLess(float(transfer), 1e-6)


class MaskingMargin(unittest.TestCase):
    """Section 3 'Randomizer injection' and 'The counted margin (milestone M1)', Section 5."""

    TRACE_LEN, EXEMPT, QUERIES, EXT_DEGREE = 128, 63, 42, 3

    def test_masked_rows_are_66_to_127(self):
        last_src = self.TRACE_LEN - 1 - self.EXEMPT
        self.assertEqual(last_src, 64)
        rows = list(range(last_src + 2, self.TRACE_LEN))
        self.assertEqual((rows[0], rows[-1], len(rows)), (66, 127, 62))

    def test_corrected_margin_is_14_from_48_observed_values(self):
        b = self.TRACE_LEN - (self.TRACE_LEN - 1 - self.EXEMPT + 2)
        ood = 2 * self.EXT_DEGREE
        self.assertEqual(self.QUERIES + ood, 48)
        self.assertEqual(b - (self.QUERIES + ood), 14)

    def test_old_count_gives_18(self):
        b = self.TRACE_LEN - (self.TRACE_LEN - 1 - self.EXEMPT + 2)
        self.assertEqual(b - (self.QUERIES + 2), 18)

    def test_exempt_at_most_half_trace(self):
        self.assertLessEqual(self.EXEMPT, self.TRACE_LEN // 2)


if __name__ == "__main__":
    unittest.main()
