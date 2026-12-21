# Changelog

Paper versions are dated revisions on susylabs.com; repository releases are tagged to match
(`paper-YYYY-MM-DD`).

## 22 December 2026 (repository only; paper unchanged)

- vqe-useful-work is now public: link changed to https://github.com/SusyLabs-Research/vqe-useful-work.

- README: one-line summary, badges, quick start with measured output, BibTeX with the concept DOI;
  the Rust M1 test result is now recorded (it passes); vqe-useful-work link points at the paper page.
- Adds continuous integration: unit tests, sampler-bias output diff and the 22-citation check against
  `21ab871`, actions pinned by commit SHA.
- Release `paper-2026-12-09` now carries the paper, a source archive and SHA-256 checksums as assets.

## 21 December 2026 (repository release prep)

- `PAPER.md`: adds the dated note of 21 December 2026 from susylabs.com. Text otherwise unchanged.
- Fixes the `url` in `CITATION.cff` (it contained a stray fragment of the title) and the old title
  in `LICENSE`.
- Adds `SECURITY.md`, this changelog, a status line and a citation section.
- Re-ran the reproduction on 21 December 2026: 7 of 7 tests pass; sampler bias output identical;
  22 of 22 citations hold at `21ab871`. The Rust M1 test was run for the first time (see README).

## 10 December 2026

- Aligned to the paper revised on 9 December 2026. Evidence recorded in `evidence/`.

## 3 July 2026

- Paper first published at https://susylabs.com/papers/masked-trace-stark-zk-roadmap.
