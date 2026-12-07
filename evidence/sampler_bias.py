"""Exact bias of the masking-path sampler: uniform u64 reduced modulo the Goldilocks prime.

Prints the exact total-variation distance per element and the union-bound epsilon terms for the
opening circuit (62 rows x 12 columns) and the transfer (62 rows x 62 columns).
Run: python3 evidence/sampler_bias.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))
from test_roadmap_numbers import GOLDILOCKS_P, reduction_tv_distance  # noqa: E402

tv = reduction_tv_distance(64, GOLDILOCKS_P)
print(f"p = 2^64 - 2^32 + 1 = {GOLDILOCKS_P}")
print(f"TV per element (exact) = {tv}")
print(f"TV per element = {float(tv):.6e} = {float(tv * 2**32):.10f} x 2^-32")
print(f"opening  (62 x 12 = 744 elements), union bound: {float(744 * tv):.4e}")
print(f"transfer (62 x 62 = 3844 elements), union bound: {float(3844 * tv):.4e}")
