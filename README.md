# masked-trace-stark-zk

Reproduction code for the SusyLabs Research proof roadmap toward statistical zero-knowledge for masked-trace STARKs: exact sampler bias, epsilon terms, margin arithmetic, and an automated check that the paper's code citations hold.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25493445.svg)](https://doi.org/10.5281/zenodo.25493445)
[![ci](https://github.com/SusyLabs-Research/masked-trace-stark-zk/actions/workflows/ci.yml/badge.svg)](https://github.com/SusyLabs-Research/masked-trace-stark-zk/actions/workflows/ci.yml)
[![Licence: MIT (code)](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE)
[![Licence: CC BY 4.0 (paper)](https://img.shields.io/badge/paper-CC%20BY%204.0-lightgrey.svg)](LICENSE-PAPER)
[![Status: preprint](https://img.shields.io/badge/status-preprint%2C%20open%20for%20peer%20review-orange.svg)](https://susylabs.com/papers/masked-trace-stark-zk-roadmap)

**Status: Preprint, open for peer review; not yet peer reviewed.** Paper: <https://susylabs.com/papers/masked-trace-stark-zk-roadmap>

Reproduction material for the paper **"Toward Statistical Zero-Knowledge for Masked-Trace STARKs: A
Proof Roadmap and the Plonky3 Construction"** (Ash Brown, SusyLabs Research, preprint, first published
3 July 2026 at <https://susylabs.com/papers/masked-trace-stark-zk-roadmap>, revised 9 December 2026).
The current text, with its revision note, is in `PAPER.md`.

## Quick start

Python 3.10 or later, standard library only, and git.

```
git clone https://github.com/SusyLabs-Research/masked-trace-stark-zk
cd masked-trace-stark-zk
python3 -m unittest discover -s tests
python3 evidence/sampler_bias.py
```

Expected output (measured 22 Dec 2026, x86_64, Python 3.12.3; under 1 s in total):

```
Ran 7 tests in 0.158s

OK
...
TV per element = 2.328306e-10 = 0.9999999995 x 2^-32
opening  (62 x 12 = 744 elements), union bound: 1.7323e-07
transfer (62 x 62 = 3844 elements), union bound: 8.9500e-07
```

## Where the code is

This repository holds **no STARK code**. Both constructions the paper analyses (the Plonky3 path and
the frozen Winterfell masking path), their provers, verifiers and the masking-margin regression test
(milestone M1) live in the public artifact repository:

- <https://github.com/SusyLabs-Research/pq-confidential-stark>, folders `plonky3/` and `masking/`.
- The revised paper cites this URL. The old location `QuantumAI-Blockchain/qbc-confidential-zk`, used
  in the first version, redirects here on GitHub (checked 10 Dec 2026).
- The paper's `file:line` citations are against commit `21ab871`. Commit `4239d4c` differs
  from `21ab871` only in `LICENSE`, `PAPER.md` and `README.md`; `masking/` and `plonky3/` are
  byte-identical, and every checked citation holds at both commits (below). The artifact repository has
  since moved on (head `3702628` on 10 Dec 2026, with code changes in `masking/` and `plonky3/`), and
  only 13 of 22 citations hold there; use `21ab871`, the commit the paper pins.
- The paper also cites a development crate `qbc-pq-confidential` at commit `b85f1e5`. It is private
  (checked 10 Dec 2026) and is not reproduced or referenced as a dependency here (see "Open questions").

This repository adds only what the paper derives that the artifact repository does not already
test: the exact sampler bias, the epsilon terms, the margin arithmetic including the old count, and an
automated check that the paper's citations still point at the code they describe.

## What the paper claims

It does **not** prove zero-knowledge. It is a roadmap: it separates the Plonky3 path from the
frozen masked-trace path (the object of the simulator proof). Its revision note of 9 December 2026
says version 2.0.0 of the companion paper supersedes its status statements: the Plonky3 path is not
live with the properties described, its amount hiding is supported by evidence and is not formally
proven, and the version 1 word "inherited" is withdrawn. The paper still maps lemmas L0 to L7 to what the code
supplies, reports that only milestone M1 is done, and discloses three obstacles: a modulo-p sampler
bias (L2), no zero-knowledge layer in the pinned FRI library (L5), and unsalted Merkle leaves on the
masking path (L6). Closing the proof needs a named external cryptographer.

## Repository map

| Path | What it is |
|---|---|
| `PAPER.md` | The current susylabs.com text (revised 9 Dec 2026, revision note included) under a header giving the date and place of publication. |
| `tests/test_roadmap_numbers.py` | 7 unit tests for the sampler bias and the margin arithmetic. |
| `evidence/sampler_bias.py` | Prints the exact per-element bias and the epsilon terms. |
| `evidence/check_citations.py` | Checks 20 `file:line` citations and 2 lockfile pins against the artifact repository at a given commit. |
| `evidence/*.txt` | Recorded output (re-run 10 Dec 2026). |

## Reproduce the paper: claim to evidence

| # | Paper claim (section) | Evidence | Status |
|---|---|---|---|
| Z1 | Masking constants: `TRACE_LEN = 128`, `EXEMPT = 63`, `STATE_WIDTH = 12`; exemptions wired into the AIR (3) | `evidence/check_citations.py` (zk_commit.rs:34-43, 103-104) | evidenced (source matches) |
| Z2 | Rows 66 to 127, 62 rows per column, are filled with `rand_felt()`, including all transfer columns (3) | `test_masked_rows_are_66_to_127`; citations zk_commit.rs:245-250, zk_transfer.rs:289-294 | evidenced |
| Z3 | Masking margin B - (Q + ood) = 62 - (42 + 6) = 14, i.e. 48 observed values against 62 free rows (3, M1) | `test_corrected_margin_is_14_from_48_observed_values`; citations lib.rs:304-323, 332-343; the Rust test itself is `masking_margin_is_positive_and_matches_paper` in pq-confidential-stark | evidenced (arithmetic); Rust test passes (see Recorded results) |
| Z4 | The old count `num_queries() + 2` gives 18, not 14 (2.2, 5) | `test_old_count_gives_18`; corrected count at zk_commit.rs:369-388 | evidenced |
| Z5 | `rand_felt()` reduces a uniform u64 modulo p = 2^64 - 2^32 + 1 with no rejection step, bias about 2^-32 per element, so "statistical distance zero" is not literal (3, 4.2 L2) | citation zk_commit.rs:203-207; `test_goldilocks_bias_is_about_2_to_minus_32` (exact TV = 0.9999999995 x 2^-32); closed form checked by brute force on three small analogues | **proven** (exact arithmetic) |
| Z6 | L2 epsilon terms of order 62 x 12 x 2^-32 (opening) and 62 x 62 x 2^-32 (transfer) (4.2 L2) | `test_epsilon_terms_for_opening_and_transfer`; `evidence/sampler_bias.out.txt` (1.73e-7 and 8.95e-7 by union bound) | proven (union bound) |
| Z7 | Masking path options `ProofOptions::new(42, 8, 20, Cubic, 8, 31)`; stale doc comment says 27 queries, grinding 16; Winterfell pinned at 0.9.0 (2.2) | citations lib.rs:252, 257; Cargo.lock pin | evidenced (source matches) |
| Z8 | Plonky3 path: quadratic extension, `Poseidon2Goldilocks<8>`, `log_blowup 3`, 32 queries, 16 query PoW bits, 8 trace rows, the unexplained `4` in `MyPcs::new`, p3 pinned at 0.6.1 (2.1) | citations config.rs:27-28, 47-58, 67; opening.rs:30; Cargo.lock pin | evidenced (source matches) |
| Z9 | L5 open (no FRI ZK layer), L6 computational on the masking path (unsalted leaves), salted leaves on the Plonky3 path, no proof-assistant artifact, only M1 done (4, 5) | the paper's reading of the pinned libraries; not testable by a script here | not evidenced here (statement about absence, read from source) |

## Reproduce

Requires Python 3.10 or later, standard library only (tested with Python 3.12.3), and git.

```
python3 -m unittest discover -s tests -v
python3 evidence/sampler_bias.py
git clone https://github.com/SusyLabs-Research/pq-confidential-stark
python3 evidence/check_citations.py pq-confidential-stark 21ab871
# The M1 regression test itself (Rust, stable toolchain):
cd pq-confidential-stark/masking && cargo test --release masking_margin
```

## Recorded results (re-run 10 Dec 2026, Python 3.12)

- `tests/`: 7 run, 7 passed (`evidence/test-output.txt`).
- Citation check: 22 of 22 hold at `21ab871` and at `4239d4c`; 13 of 22 at the current artifact head
  `3702628`, which is later than the pinned commit (`evidence/check_citations.*.out.txt`).
- Sampler bias: exact TV per element = 0.9999999995 x 2^-32 = 2.328e-10; union-bound epsilon terms
  1.73e-7 (opening) and 8.95e-7 (transfer).
- The Rust M1 test `masking_margin_is_positive_and_matches_paper` passes (1 passed, 0 failed) in
  pq-confidential-stark CI on 22 Dec 2026 at artifact head `9a46ba5`
  ([run](https://github.com/SusyLabs-Research/pq-confidential-stark/actions/runs/50825503817)), and locally at the pinned commit `21ab871` on 22 Dec 2026 (1 passed, 0 failed)..

## Proven, evidenced, not claimed

- **Proven**: the per-element sampler bias and the union-bound epsilon terms (exact rational
  arithmetic); the margin arithmetic 14 and 18 from the published constants.
- **Evidenced**: that the cited source lines contain the constants and code the paper describes.
- **Not claimed**: zero-knowledge of either construction; anything about L0, L1, L3 to L7 beyond the
  paper's own statements; that the network verifier byte-matches the artifact crates.

## Limits

- The union bound is an upper bound on the sampler contribution only; it is not an epsilon for the
  whole transcript.
- The citation check confirms text at the cited lines; it does not check the paper's interpretation.
- Empirical distinguisher figures from the prior paper are re-runnable in pq-confidential-stark but not
  bit-reproducible (fresh entropy, no committed seeds), as the paper says in Section 5.

## Related SusyLabs research

The other SusyLabs Research repositories are [pq-confidential-stark](https://github.com/SusyLabs-Research/pq-confidential-stark) (the code this roadmap analyses) and [vqe-useful-work](https://github.com/SusyLabs-Research/vqe-useful-work) (reproduction code for the VQE useful-work paper). The full list of papers, and of the work
in progress with its status (live, built, designed or planned), is on the
[organisation page](https://github.com/SusyLabs-Research) and at
[susylabs.com/research](https://susylabs.com/research).

## Open questions

1. The paper cites a development crate `qbc-pq-confidential` at `b85f1e5` that is not public; it
   is not cloned, copied or linked here, and whether its in-module test matches the corrected count
   is still open in the paper.
2. The Rust margin test now runs in pq-confidential-stark CI on every push; the paper stays pinned to `21ab871`.
3. At artifact head `3702628` (10 Dec 2026) only 13 of 22 citations hold; the paper stays pinned to `21ab871`.
4. A possible code fix for the L2 sampler bias (carry the epsilon term, or rejection sampling in
   `rand_felt()`) would belong in pq-confidential-stark; it is not done.

## Cite

```bibtex
@misc{susylabs2026maskedtrace,
  title        = {Toward Statistical Zero-Knowledge for Masked-Trace {STARKs}: A Proof Roadmap and the {Plonky3} Construction},
  author       = {Ash Brown},
  year         = {2026},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.25493445},
  howpublished = {\url{https://susylabs.com/papers/masked-trace-stark-zk-roadmap}},
  note         = {Preprint, open for peer review}
}
```

Machine-readable metadata is in `CITATION.cff` (GitHub shows a "Cite this repository" button).
Security-sensitive findings: see `SECURITY.md` (research@susylabs.com).

## Licence

Code: MIT ([`LICENSE`](LICENSE)). Paper text (`PAPER.md`): CC BY 4.0 ([`LICENSE-PAPER`](LICENSE-PAPER)). Copyright SusyLabs Pty Ltd. See also `CITATION.cff`.
