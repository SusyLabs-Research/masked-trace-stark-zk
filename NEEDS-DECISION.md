# Needs decision before publishing

Nothing here has been published.

1. **Artifact URL and commit in the published text.** `PAPER.md` (kept unchanged) points to
   `github.com/QuantumAI-Blockchain/qbc-confidential-zk` at `21ab871`. That repository is now
   `SusyLabs-Research/pq-confidential-stark`. The README points to the new location and shows that
   `masking/` and `plonky3/` are unchanged from `21ab871` to `4239d4c`. Decide whether to confirm
   GitHub redirects the old URL, or to add a dated revision note to the paper on susylabs.com.

2. **Development crate `qbc-pq-confidential` at `b85f1e5`.** The paper cites it (the M1 commit title
   and the old `num_queries() + 2` count). Its public status is not confirmed here, so it is not cloned,
   copied or linked as a dependency. Decide whether it is public, and whether the paper's
   recommendation to reconcile its in-module test with the corrected count has been done.

3. **Rust M1 test not run.** `~/bin/cargo-safe` was not present on the build machine, so per the build
   rules no cargo command was run. Decide whether to run
   `cargo test --release masking_margin` in pq-confidential-stark/masking under the sandboxed runner and
   add the output to `evidence/` before publishing.

4. **Possible code fix for the L2 sampler bias.** The paper offers two routes: carry the epsilon term,
   or switch `rand_felt()` to rejection sampling. A code change would land in pq-confidential-stark
   (frozen path), not here. Not done; owner decision.

No code or detail beyond what the paper already discloses was needed for these reproductions.
