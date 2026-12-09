# Needs decision

Updated 10 Dec 2026 against the paper revised on susylabs.com on 9 Dec 2026.

## Settled by the revised paper

- **Artifact URL.** The revised paper cites `SusyLabs-Research/pq-confidential-stark` and carries a
  dated revision note. The old URL `QuantumAI-Blockchain/qbc-confidential-zk` redirects there on
  GitHub (checked 10 Dec 2026).
- **Status of the Plonky3 path.** The revision note says version 2.0.0 of the companion paper
  supersedes the status statements; the README now follows it.

## Still open (owner decision)

1. **Development crate `qbc-pq-confidential` at `b85f1e5`.** The paper still cites it by URL, but the
   repository is private (checked 10 Dec 2026). It is not cloned, copied or linked as a dependency
   here. Decide whether to publish it or change the citation, and whether its in-module test has been
   reconciled with the corrected count (the paper still lists this as open).
2. **Rust M1 test not run.** No cargo command was run for this repository (the build lane belongs to
   another seat). `cargo test --release masking_margin` in `pq-confidential-stark/masking` at
   `21ab871` is still owed; until then the evidence is the citation check and the arithmetic tests.
3. **Artifact head has moved.** At `3702628` only 13 of 22 citations hold. Decide whether the paper
   should stay pinned to `21ab871` (current position) or be re-cited.
4. **Possible code fix for the L2 sampler bias** (carry the epsilon term, or rejection sampling in
   `rand_felt()`). It would land in pq-confidential-stark, not here. Not done.
