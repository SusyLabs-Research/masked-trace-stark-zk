# Toward Statistical Zero-Knowledge for Masked-Trace STARKs: A Proof Roadmap and the Plonky3 Construction

Ash Brown, SusyLabs Research / QuantumAI Blockchain. Preprint, for peer review.

> First published 3 July 2026 at https://susylabs.com/papers/masked-trace-stark-zk-roadmap. The text below is the current text on susylabs.com (revised 9 December 2026, dated note 21 December 2026), including its revision notes. Relative links (for example `/papers/...`) resolve against https://susylabs.com.

*Note, 21 Dec 2026: "sovereign Layer-1" in this paper means the QBC network runs as its own chain. It is governed and permissioned today (approved validators); the title is unchanged as published.*

*Revision note, 9 December 2026: this roadmap was written against version 1 of the companion paper. Version 2.0.0 of [Post-Quantum Confidential Transactions with In-Runtime STARK Verification](/papers/pq-confidential-stark) supersedes its status statements: the Plonky3 path is not live with the properties described here (the confidential calls on the QBC network are being upgraded), and its amount hiding is supported by evidence and is not formally proven, so the word "inherited" below should be read as the version 1 claim, now withdrawn. The artifact repository is <https://github.com/SusyLabs-Research/pq-confidential-stark>. The roadmap's open problems stand.*

## Status of claims

This box states the epistemic status of every load-bearing claim before the paper makes it. We
use four labels throughout. **Measured** means observed from running code or read directly from a
pinned source tree with a file and line citation. **Designed** means implemented in code as an
engineering decision, without an accompanying mathematical proof. **Planned** means named in the
Appendix A roadmap of the prior paper but not yet started or only partially started. **Open** means
an unresolved obligation that we do not know how to discharge from the material in these
repositories alone.

- **Measured.** The two constructions, their pinned versions, the masking constants
  (`TRACE_LEN = 128`, 62 random rows, margin 14), and the M1 regression test all exist and are cited
  to file and line against the checked-out trees.
- **Designed.** The Plonky3 path uses a hiding polynomial commitment with salted Merkle leaves; the
  Winterfell path fills trailing trace rows with fresh randomness. Both are implemented; neither
  carries a written proof of the zero-knowledge property in these repositories.
- **Planned.** Lemmas L2 through L7 of the prior paper's Appendix A. The counting for L2 is
  mechanized (M1); the underlying proofs L2 through L7 are not written anywhere in these trees.
- **Open.** A completed simulator. There is no Lean, Coq, or Isabelle artifact, no written
  simulator, and at least three technical obstacles (a sampler bias, the FRI library's lack of a
  hiding layer, unsalted Merkle leaves on the masking path) stand between the current material and a
  statistical zero-knowledge theorem. **This paper does not prove zero-knowledge. It is a roadmap and
  an invitation for an external cryptographer to complete the proof.**

## Abstract

Our prior work presented a
[post-quantum confidential transaction system](https://learn.qbc.network/post-quantum-private-transactions)
on a [sovereign Layer-1](https://qbc.network) and
named, as its principal open problem, a formal zero-knowledge proof of the masked-trace STARK
construction. This paper does not close that problem. It does two smaller and honest things. First,
it separates the two constructions that now coexist in the peer-review repository so that the object
of the proof is unambiguous: a Plonky3 path (version 1 of the companion paper) whose hiding was described as **inherited** from a
hiding polynomial-commitment scheme under one clearly stated library assumption, and a **frozen**
Winterfell masked-trace path, retired from the chain, that is the subject of the formal
simulator argument. Second, it maps the Appendix A lemma plan (L0 through L7) of the prior paper onto
exactly what the pinned source code provides today and what remains missing. We report the one
milestone that is done, the mechanization of the masking-margin count (M1), and we are explicit that
nothing beyond it exists: there is no proof-assistant file, no written simulator, and no external
review. We further disclose three issues that a proof must confront and that the prior paper did not
foreground: the trailing-row sampler reduces a uniform 64-bit integer modulo the Goldilocks prime and
so carries an approximately 2 to the minus thirty-second bias per element, which contradicts a literal
reading of "statistical distance zero" in lemma L2; the pinned FRI library has no zero-knowledge layer,
so lemma L5 is genuinely open on the masking path; and that path's Merkle leaves are unsalted, so lemma
L6 is computational at best. We conclude that completing the simulator requires a named external
cryptographer, and we scope precisely what they would need to do.

**Artifact availability.** The two constructions, the provers and verifiers, the empirical and
panic-safety batteries, and the masking-margin regression test discussed here are published at
<https://github.com/SusyLabs-Research/pq-confidential-stark> (peer-review artifact, single squashed
commit `21ab871`) and, for the development crate, at
<https://github.com/QuantumAI-Blockchain/qbc-pq-confidential> (commit `b85f1e5`). All file and line
citations in this paper are against those checked-out trees. Chain runtime, pallet, and host-function
code are intentionally out of scope of both repositories, so the network verifier wiring is not
independently reviewable from them.

## 1. Introduction

The prior paper,
["Post-Quantum Confidential Transactions with In-Runtime STARK Verification on a Sovereign Layer-1"](/papers/pq-confidential-stark),
argued and tested soundness, implemented amount-hiding, and stated plainly that a
formal zero-knowledge proof of the masking construction was "the principal open problem for which we
invite peer review." Its Appendix A went further than most such statements: it wrote out a target
definition (non-interactive honest-verifier zero-knowledge in the random-oracle model), a transcript
object, a two-track lemma plan, and a milestone list M1 through M7. This paper is the continuation of
that appendix. It reports progress against the plan, and, more importantly, it is honest about how
little of the plan is discharged and about several technical facts that the appendix's prose glossed.

Three things were left genuinely open by the prior paper, and this paper addresses each in turn.

**What is the object of the proof, exactly.** The prior paper described "the natively zero-knowledge
path" and "the masking path" as two tracks but interleaved them. In the current repository they are two
distinct crates with two distinct proof stories (Measured; `README.md:14-17`). Track I, the Plonky3
path, described in version 1 of the companion paper, does not mask the trace at all; its hiding is a property of the
commitment scheme, contingent on a library assumption we must state. Track II, the Winterfell masking
path, is frozen and retired from the chain (Measured; `README.md:16`, prior paper lines 547-550),
and it is the construction whose simulator we owe. Section 2 makes this separation precise so that a
reviewer knows which artifact each lemma is about.

**What the code actually supplies toward the proof.** Appendix A stated lemmas L0 through L7 as prose.
It did not say, lemma by lemma, which are backed by running code, which are counting exercises, and
which have no artifact of any kind. Section 4 does that mapping.

**What contradicts the appendix's own claims.** The appendix asserts that the trace openings are
"simulatable with statistical distance zero" (prior paper lines 511-512, Appendix A.7 L2). Reading the
sampler, that is not literally true: the randomizer draws eight bytes and reduces them modulo the
Goldilocks prime with no rejection step, which is not exactly uniform over the field (Measured;
`zk_commit.rs:203-207`). Separately, the appendix's Track II L5 reduces to "the standard FRI
zero-knowledge argument", but the pinned FRI library contains no such layer to inherit from (Measured;
the masking path calls the stock prover, `zk_commit.rs:257-293`). We surface both, and the unsalted
Merkle issue for L6, in Sections 3 and 4 rather than leaving them implicit.

We claim no new proof in this paper. We claim a clean statement of the problem, an accurate accounting
of what exists, and a scoped handoff to an external cryptographer.

## 2. The two constructions

The repository holds two AIR-plus-prover-plus-verifier stacks. They share the Rescue-Prime commitment
and are bit-compatible on the hash (Measured; `tests/rescue_compat.rs`, `constants.rs` generated from
Winterfell's `Rp64_256`), but their zero-knowledge stories are different in kind.

### 2.1 Track I: the Plonky3 path (hiding as described in version 1)

The [Plonky3 construction](https://qbc.network/blog/proven-hiding-confidential-transfers-plonky3)
is the Plonky3 crate `qbc-pq-confidential-p3` (Measured;
`README.md:14`, prior paper Appendix B.1 spec 156 and spec 157). Its traces are short and unmasked:
eight rows, with no randomizer tail (Measured; `TRACE_ROWS = 8` at `opening.rs:30`, `open_pub.rs:27`,
`transfer.rs:36`). Hiding is not hand-rolled here. It is a property of the polynomial-commitment
scheme: `HidingFriPcs` with `MerkleTreeHidingMmcs`, whose Merkle leaves are **salted** and whose salts
are drawn from a ChaCha20 stream seeded with 256 bits of operating-system entropy (Designed;
`config.rs:1-11`, `config.rs:31-43`, `config.rs:82-92`, audit fix F4 at `config.rs:22-25`). The
verifier draws no hiding randomness and uses a fixed zero seed (Measured; `config.rs:74-76`).

Pinned versions are the p3 family at `0.6.1` from crates.io (Measured; `plonky3/Cargo.toml:8-19` plus
committed `Cargo.lock`, for example `p3-fri 0.6.1`). The challenge field is the **quadratic** extension
`BinomialExtensionField<Goldilocks, 2>` and the duplex hash is `Poseidon2Goldilocks<8>` (Measured;
`config.rs:27-28`), which differ from the Winterfell path's cubic extension and Blake3. FRI parameters
are `log_blowup: 3`, `num_queries: 32`, `query_proof_of_work_bits: 16`, `commit_proof_of_work_bits: 0`,
fold arity two, constant final polynomial (Measured; `config.rs:47-58`), for a blowup of eight and a
query count tuned toward the ninety-six-bit conjectured target (Designed; prior paper Appendix A.8 line
592). The verifier's parameters are hard-coded in `zk_config_verify()` (Measured; `config.rs:74-76`), so
a proof under weaker parameters simply fails to verify.

The hiding of Track I therefore rests on one stated assumption, lemma L0 of the prior paper: that
`HidingFriPcs` as pinned at 0.6.1 is honest-verifier zero-knowledge. **That assumption is not
discharged in these repositories.** There is no citation artifact, no vendored upstream analysis, and no
independent review of the exact pinned crate (Open; the prior paper committed to "citing the system's
published analysis and, for our exact pinned version, an independent review", lines 486-489, and neither
is present). Two concrete unknowns block even stating L0 crisply: whether p3 0.6.1's `HidingFriPcs`
ships a written zero-knowledge theorem usable as the assumption, and the meaning of the numeric `4` in
`MyPcs::new(dft, val_mmcs, fri_params, 4, rng_pcs)` (Open; `config.rs:67`), which is plausibly the added
random-codeword width or salt-element count but must be confirmed against upstream. Whether Plonky3
0.6.1 `HidingFriPcs` carries a citable HVZK theorem, and the precise semantics of the `4` parameter in
`MyPcs::new`, are being confirmed against the upstream crate and will be reported in a forthcoming
revision.

### 2.2 Track II: the frozen Winterfell masking path (the proof object)

The masking crate `qbc-pq-confidential` (mirrored at `qbc-confidential-zk/masking/`) is the prior
masked-trace construction, "retired from the live chain; documented here for the record and for the
Track II proof" (Measured; `README.md:16-17`). It is the object of the formal simulator argument, and
it is frozen: both repositories are single commits with pinned lockfiles, so its constants are immutable
and citable as such (Measured; single commits `21ab871` and `b85f1e5`; `masking/Cargo.lock` pins
`winterfell 0.9.0`).

Its FRI and security parameters are `ProofOptions::new(42, 8, 20, FieldExtension::Cubic, 8, 31)`
(Measured; `lib.rs:257`): 42 FRI queries, blowup eight, 20 grinding bits, the **cubic** Goldilocks
extension (about a 192-bit challenge space), FRI folding factor eight, and FRI maximum remainder degree
31. Acceptance is gated by `AcceptableOptions::MinConjecturedSecurity(MIN_SECURITY_BITS)` with
`MIN_SECURITY_BITS = 96`, enforced in every verify call so weak proofs fail closed (Measured;
`lib.rs:262`, `lib.rs:282`, `zk_commit.rs:320`, `zk_open.rs:297`, `zk_transfer.rs:387`). The
"96-bit conjectured" figure is Winterfell's conjectured-security formula for these options; the repo
asserts it only via that minimum, not by an independent derivation (Designed). The Fiat-Shamir coin is
`DefaultRandomCoin<Blake3_256<BaseElement>>` on both sides (Measured; `zk_commit.rs:262`,
`zk_commit.rs:321-326`).

Two documentation defects on this path are worth recording because they touch the proof. First, a stale
doc comment above `proof_options()` reads "8x blowup, 27 queries, grinding 16" while the actual options
are 42 queries and 20 grinding bits; the inner comment is correct (Measured; stale comment
`lib.rs:252`, correct inner comment `lib.rs:254-256`, actual options `lib.rs:257`). Second, and more
consequential, the two repositories disagree on the out-of-domain constraint count: the development
crate's `zk_security_margin_holds` test still uses the old `num_queries() + 2`, while the peer-review
copy uses the corrected `num_queries() + 2 * ext_degree` (Measured; old count at
`qbc-pq-confidential/src/zk_commit.rs` diff hunk old lines 370-375, corrected count at
`qbc-confidential-zk/masking/src/zk_commit.rs:377-382`). Both repositories do contain the corrected
`masking_margin()` (Measured; `qbc-pq-confidential/src/lib.rs:300`, `masking/src/lib.rs:304`), so the
divergence is confined to that one in-module test. We flag it as an open inconsistency in Section 5.

## 3. Masking mechanics as implemented (Track II)

This section reads the masking off the source so that a reviewer can check the numbers the proof will
have to use. All citations are to `masking/src/` (identical logic in `qbc-pq-confidential/src/`).

**Trace geometry.** `STATE_WIDTH = 12`, `TRACE_LEN = 128`, `REAL_ROWS = 64`, `EXEMPT = 63`,
`DIGEST_ROW = 7`, `DIGEST_SIZE = 4`, `CAPACITY_INIT = 2`, `VALUE_CELL = 4`, `BLIND_CELL = 5`
(Measured; `zk_commit.rs:34-43`). The AIR sets `set_num_transition_exemptions(EXEMPT)` (Measured;
`zk_commit.rs:103-104`, `zk_open.rs:98-99`, `zk_transfer.rs:132-133`).

**Randomizer injection.** With `last_src = TRACE_LEN - 1 - EXEMPT = 64`, the continuous Rescue rounds
fill rows 0 through 65, and rows 66 through 127, which is 62 rows, are filled with `rand_felt()` in
every column (Measured; mask loop `zk_commit.rs:245-250`, also `zk_open.rs:204-208`, and for the
transfer all 62 columns including `vheld`, `d`, `bit`, and `acc` at `zk_transfer.rs:289-294`). So the
masking budget is 62 free random rows per column.

**The sampler and its bias.** `rand_felt()` draws eight bytes from `getrandom` and constructs
`BaseElement::new(u64)` (Measured; `zk_commit.rs:203-207`). `BaseElement::new` reduces a uniform 64-bit
integer modulo the Goldilocks prime p = 2^64 minus 2^32 plus 1, which is **not** exactly uniform over
the field; the bias is approximately 2 to the minus thirty-second per element, and there is no rejection
sampling in the code (Measured; `zk_commit.rs:203-207`). This is the fact that a literal "statistical
distance zero" claim in lemma L2 cannot survive; Section 4 treats it as an epsilon term or a code fix.

**The counted margin (milestone M1).** `masking_margin()` derives the free rows
`B = TRACE_LEN - (last_src + 2) = 62`, the query count `Q = opts.num_queries() = 42`, the out-of-domain
contribution `ood = 2 * ext_degree = 2 * 3 = 6`, and `margin = B - (Q + ood) = 14` (Measured;
`lib.rs:304-323`). The regression test `masking_margin_is_positive_and_matches_paper` asserts exactly
the tuple (62, 42, 6, 14) and that the margin is strictly positive (Measured; `lib.rs:332-343`), and a
secondary in-module check `zk_security_margin_holds` re-derives it and also asserts
`EXEMPT <= TRACE_LEN / 2` (Measured; `zk_commit.rs:369-388`). The prior paper's phrasing "48
constraints versus 62 free rows" lives in code as 48 = 42 queries + 6 out-of-domain base-field
coordinates (two out-of-domain rows times cubic degree three) against 62 = rows 66 through 127. The
42-versus-48 correction history is documented in the prior paper (lines 209-215, Appendix A.3 lines
405-409).

M1 is the one milestone that is **done** (Measured; commit `b85f1e5` is titled exactly "feat(zk):
Track II M1: mechanize masking-margin counting as a regression test"). It converts a hand calculation
into a continuous-integration gate: lowering the masking or raising the query count now fails a test
rather than silently eroding the margin. It is not, and does not claim to be, a zero-knowledge proof. It
counts; it does not simulate.

**What the count does not implement.** The out-of-domain frame itself, the two-row frame at z and g*z
over the cubic extension, is Winterfell library behavior in `winter-prover` and `winter-verifier` 0.9.0.
It is counted in this repository but not implemented or vendored here (Measured; counted at
`lib.rs:313-320`, library-side otherwise). Any proof that leans on the exact out-of-domain evaluation,
including how boundary polynomials are divided out before the frame is evaluated, must read the pinned
crate, which is not in these trees.

**Transfer and context specifics.** The transfer uses `RANGE_BITS = 62`, `MAX_VALUE = 1 << 62`, trace
width 62 columns, 63 transition constraints, 64 boundary assertions, a verifier-side fee bound rejecting
`fee >= MAX_VALUE`, and a fee-wraparound proof-of-concept regression (Measured; `zk_transfer.rs:48-50`,
`58`, `114`, `131-133`, `404-406`, `476-496`). Context binding packs a 32-byte context injectively as
eight 4-byte field elements, seeds it into the Fiat-Shamir coin via `to_elements`, and is exercised by a
`wrong_context_rejected` regression including a one-byte destination flip (Measured;
`zk_open.rs:58-66`, `72-79`, `348-359`).

## 4. The proof roadmap: L0 through L7 against the code

This section takes the prior paper's Appendix A lemma plan and states, for each lemma, the artifact
class (Measured, Designed, Planned, or Open) and precisely what a cryptographer would still have to
produce. The prior paper's two-track structure is retained: Track I is the inherited-hiding argument for
Plonky3, Track II is the simulator for the masking path.

### 4.1 Track I lemmas

- **L0 (library zero-knowledge; assumption).** *Open.* No citation artifact, review report, or analysis
  of `HidingFriPcs` 0.6.1 exists in either repository (Open; prior paper lines 486-489). Deliverable: a
  written statement of the assumption keyed to the exact pinned version, plus a commissioned independent
  review (milestone M2). An upstream or independent HVZK analysis of Plonky3 0.6.1 `HidingFriPcs` is
  not yet in hand and is a prerequisite for stating L0 crisply.
- **L1-PI (public-input injectivity).** *Designed, not proven.* The injective packing is implemented and
  empirically exercised (Measured; `zk_open.rs:58-66`, `open_pub.rs:36-44`, and the
  `adversarial_public_inputs.rs` "Reviewer M-2" battery). The prior paper calls this "a few lines of
  field arithmetic" (lines 489-493), but that written proof does not exist as an artifact (Planned).
- **L1-FS (Fiat-Shamir witness-independence).** *Planned.* No written artifact (Open for the write-up).
  The claim is that every transcript-seeding value is a function of the public statement; the Plonky3
  absorption order that would make this precise is `p3-uni-stark` 0.6.1 internals and is not documented
  in these trees (Open; `transfer.rs:246`, `291`, `open_pub.rs:160`, `184`). The `p3-uni-stark` 0.6.1
  public-value absorption order must be read from the upstream crate and is left to a forthcoming
  revision.

Given L0, the prior paper's Track I argument is that the library simulator runs on the AIR with public
inputs x, and L1-PI with L1-FS guarantee nothing else depends on the witness (prior paper lines
498-500). That argument is short and, we judge, close to complete **on paper**, but it is not written
down and L0 is not discharged, so Track I is not proven today.

### 4.2 Track II lemmas

- **L2 (trace openings; the masking margin).** *Counting mechanized (M1); proof unwritten.* The code
  supplies 62 fresh rows per column, the count, and the exemption wiring (Measured; `zk_commit.rs:245-250`,
  `lib.rs:304-323`, `zk_commit.rs:103-104`). Missing for a formal proof: (1) a conditional-uniformity
  lemma showing the 48 observed base-field linear functionals (42 query evaluations on the blowup-eight
  coset plus 6 out-of-domain coordinates) are linearly independent of the witness-determined part, or a
  treatment of the dependent case; (2) a distinctness argument for the 42 query positions and for z, g*z,
  since nothing in the repository guarantees position distinctness (Winterfell dedupes positions as
  library behavior, unverified here); and (3) an honest treatment of the `rand_felt` modulo-p bias, since
  "statistical distance zero" is not literally achievable with this sampler. The theorem needs an explicit
  term on the order of 62 times 12 times 2^-32 for the opening circuit, or 62 times 62 times 2^-32 for
  the transfer, or the sampler must adopt rejection sampling (Open; `zk_commit.rs:203-207`). For the
  transfer, the tail rows of the structured columns (`vheld`, `d`, `bit`, `acc`, `de`) are also randomized
  and exempted, so the lemma must be argued per column, including boundary-pinned columns (Open;
  `zk_transfer.rs:289-294`).
- **L3 (out-of-domain frame).** *Planned.* The boundary structure the simulator must respect is in
  `get_assertions` (Measured; `zk_commit.rs:158-168`, plus the public-value pin `zk_open.rs:160` and the
  64 transfer pins `zk_transfer.rs:202-225`), but the out-of-domain evaluation is `winter-prover` code, so
  the simulator's "sample a frame consistent with the boundary relations" step needs the exact library
  formula, which is not in this repository (Open).
- **L4 (composition openings).** *Planned.* Entirely library code (Measured;
  `DefaultConstraintEvaluator`, `zk_commit.rs:264-265`, `285-292`). The claim that a composition value at
  a point is determined by the trace frame there must be checked against `winter-prover` 0.9.0's DEEP
  composition, including the batching coefficients drawn from the coin. No repository artifact (Open).
- **L5 (FRI transcript; the open obligation).** *Open.* `winter-fri` 0.9.0 has **no** zero-knowledge
  layer: no random codeword is added at the first FRI layer and no salting is configured; the masking path
  calls the stock prover (Measured; `zk_commit.rs:257-293`). Route (a) of the prior plan, carrying the L2
  underdetermination through folding (blowup eight, 42 queries, fold factor eight, remainder degree 31),
  has no code support and no written sublemma. Route (b), invoking a published FRI-zero-knowledge theorem
  whose preconditions match this instantiation, has no citation artifact. This is the lemma we cannot see
  how to close from the repository alone (Open). Closing it requires either a written route-(a) folding
  argument for these exact parameters, or a citable FRI-ZK theorem whose preconditions are met at blowup
  eight, 42 queries, fold eight, and cubic extension; neither exists in these trees today.
- **L6 (Merkle and commitment hiding).** *Open on the masking path; solved on Track I.* Winterfell 0.9's
  `DefaultTraceLde` builds **unsalted** Blake3 Merkle trees over trace-row leaves, with no salting
  configured anywhere in `masking/` (Measured). So L6 on the masking path is computational at best
  (leaf-preimage hiding of Blake3 on leaves that are full 12-element or 62-element masked rows), or it
  requires changing the construction. By contrast the Plonky3 path has salted leaves natively, with salts
  from a 256-bit-seeded ChaCha20 stream (Measured; `config.rs:31-40`, `82-92`), so Track I's L6 is
  information-theoretic by construction.
- **L7 (Fiat-Shamir composition in the random-oracle model).** *Open.* Needs the full Winterfell 0.9
  transcript schedule (absorption order, how `to_elements()` seeds the coin, position derivation, grinding
  check) transcribed from the pinned crates; nothing in-repo documents it, and the simulator must also emit
  a valid 20-bit grinding nonce that appears in the epsilon accounting (Open). The exact `winter-prover`
  and `winter-verifier` 0.9.0 Fiat-Shamir absorption order and query-position dedup behavior must be
  transcribed from the pinned crates and are left to a forthcoming revision.

The quantitative target of the prior paper stands unchanged: a theorem that the real and simulated
transcript distributions are within an explicit epsilon in the masking margin and the hash advantage,
giving at least k bits of statistical hiding (prior paper lines 533-535). Today the sum in that epsilon
has an unbounded L5 term, a computational L6 term on the masking path, and a nonzero L2 sampler-bias term
that the "statistical distance zero" phrasing omits.

## 5. Honest limitations

**There is no completed simulator, and no proof-assistant artifact of any kind.** A search of both trees
for Lean, Coq, or Isabelle files returns only the prior paper's own "proof assistant" sentence and the
mechanized-margin comments (Measured; no proof-assistant files exist). The prior paper's Appendix A.7
said "where feasible we will sketch the algebraic lemmas L2, L3, and L4 in a proof assistant" (lines
542-543); that work has not started. Only M1 is done; M2 through M7 have no artifacts (Planned/Open).

**Closing the proof requires a named external cryptographer.** The remaining obligations are not
engineering tasks. They require professional judgment on at least five points that we cannot settle from
the repositories: whether L5 route (a) is salvageable at blowup eight, 42 queries, fold eight, or whether
the retired path should concede route (b) or a construction change adding a random first-layer codeword;
whether unsalted Blake3 leaves force a computational L6 statement and what epsilon to attach; whether the
`rand_felt` bias term belongs in the theorem's epsilon or should be fixed in code first; whether the
out-of-domain "consistency with boundary relations" simulation step is well-defined given that Winterfell
divides out boundary polynomials before committing; and the linear-independence argument for the 48
functionals over the cubic extension. The definition of done from the prior paper (Appendix A.7,
"External review and definition of done") already names an "independent cryptographer" as a required
reviewer; we restate that this reviewer is a prerequisite, not a formality. The identity and engagement of the
external cryptographer who will author and review L2 through L7 for Track II and L0 with L1 for Track I
remain to be settled, and we invite that collaboration.

**An open inconsistency between the two repositories.** The development crate `qbc-pq-confidential` still
carries the old, incorrect out-of-domain count `num_queries() + 2` in its `zk_security_margin_holds`
test, while the peer-review copy uses the corrected `num_queries() + 2 * ext_degree` (Measured;
`qbc-pq-confidential/src/zk_commit.rs` old lines 370-375 versus `masking/src/zk_commit.rs:377-382`). The
two repositories should be reconciled; a reviewer reading the development crate would see a margin of 18,
not the corrected 14, in that one test. Both repositories do agree on the corrected `masking_margin()`
function itself.

**The empirical evidence is re-runnable, not reproducible.** The distinguisher batteries draw fresh
operating-system entropy per run and commit no seeds or result files (Measured;
`zk_leakage.rs:21-25`, `zk_evidence.rs:19`). The published numbers (mean accuracy 0.478, and so on) exist
only in the prior paper's Section 5.2; a rerun reproduces the methodology but not the bit-identical
figures. The prior paper's T5 "FRI region" is a byte-offset heuristic over the second half of the proof
bytes, not a parsed proof section (Measured; `zk_evidence.rs:125-130`), so it is weaker corroboration for
L5 than a parsed-section version would be. Empirical corroboration is not a substitute for the missing
simulator and we do not present it as one here.

**Scope.** Chain runtime, pallet, and host-function code are excluded from both repositories (Measured;
`README.md:56-60`), so we cannot verify that the network verifier byte-matches these crates, and the prior
paper's Appendix B extrinsics are not reviewable from this material. The pre-squash development history is
also unavailable (both repositories are single commits).

## 6. Related work

The prior paper's related-work section covered the classical confidential-transaction lineage (Maxwell's
value commitments, Confidential Transactions, Bulletproofs, RingCT, Mimblewimble) and the SNARK lineage
(Zerocash, Sapling), and observed that the former rest no-inflation soundness on discrete logarithm while
the latter require trusted setup and non-post-quantum assumptions. It omitted the lattice-based
confidential-transaction literature, which is the most direct post-quantum comparison to this work and
which we add here.

MatRiCT (Esgin, Zhao, Steinfeld, Liu, and Liu, ACM CCS 2019) is a post-quantum confidential-transaction
protocol built from lattice assumptions (Module-SIS and Module-LWE) rather than hash-based STARKs,
combining lattice commitments with lattice-based range and one-out-of-many proofs. MatRiCT+ (Esgin,
Steinfeld, and Zhao, IEEE Symposium on Security and Privacy 2022) improves its proof sizes and prover
cost. These are the closest prior post-quantum private-payment systems and the natural baseline for both
of our tracks: like our work, they hide amounts and forbid inflation without a discrete-logarithm
assumption; unlike our work, their soundness rests on structured-lattice hardness rather than only on a
collision-resistant hash, and, to our knowledge, they are not deployed with an in-consensus verifier on a
sovereign chain. A careful size, prover-time, and assumption comparison against MatRiCT and MatRiCT+ is
future work; we flag here only that they belong in the comparison and were missing from the prior paper.
Exact proof-size and prover-time figures for MatRiCT and MatRiCT+ under comparable parameters, for a
like-for-like table, are deferred to that future comparison.

On the proof-technique side, the obligation this paper scopes is the zero-knowledge property of a
[FRI-based STARK](https://learn.qbc.network/zk-starks-vs-snarks). The transparent zero-knowledge STARK literature that adds a random low-degree masking
polynomial to the first FRI layer is exactly the route (a) construction our L5 would either inherit or
reproduce; the query-bounded-leakage analyses of FRI are the route (b) alternative. Naming the specific
theorem and matching its preconditions to our pinned parameters remains open (Section 4.2, L5).

## References

1. G. Maxwell. Confidential Transactions. 2015.
2. B. Bunz, J. Bootle, D. Boneh, A. Poelstra, P. Wuille, G. Maxwell. Bulletproofs: Short Proofs for
   Confidential Transactions and More. IEEE S&P, 2018.
3. E. Ben-Sasson, I. Bentov, Y. Horesh, M. Riabzev. Scalable, transparent, and post-quantum secure
   computational integrity (STARKs). 2018.
4. E. Ben-Sasson, L. Goldberg, S. Kopparty, S. Saraf. DEEP-FRI: Sampling outside the box improves
   soundness. 2019.
5. A. Szepieniec, T. Ashur, S. Dhooghe. Rescue-Prime: a Standard Specification. 2020.
6. E. Ben-Sasson, A. Chiesa, E. Tromer, M. Virza. Succinct non-interactive zero knowledge for a von
   Neumann architecture (Zerocash). USENIX Security, 2014.
7. Zcash. The Sapling protocol specification.
8. M. F. Esgin, R. K. Zhao, R. Steinfeld, J. K. Liu, D. Liu. MatRiCT: Efficient, Scalable and
   Post-Quantum Blockchain Confidential Transactions Protocol. ACM CCS, 2019.
9. M. F. Esgin, R. Steinfeld, R. K. Zhao. MatRiCT+: More Efficient Post-Quantum Private Blockchain
   Payments. IEEE S&P, 2022.
10. Winterfell: a STARK prover and verifier (Rust). Open-source library, version 0.9.0.
11. Plonky3: a toolkit for polynomial IOP-based proof systems (Rust). Open-source library, version 0.6.1.
12. A. Brown. Post-Quantum Confidential Transactions with In-Runtime STARK Verification on a Sovereign
    Layer-1. Preprint, 2026. (The prior paper this work continues.)

## Related work from the lab

- [Post-Quantum Confidential Transactions with In-Runtime STARK Verification](/papers/pq-confidential-stark), the prior paper whose Appendix A this roadmap continues
- [Our post-quantum confidential-transaction paper is open for peer review](/blog/pq-confidential-paper-for-review), the announcement and audit-disclosure summary
- [Proven-hiding confidential transfers on Plonky3](https://qbc.network/blog/proven-hiding-confidential-transfers-plonky3), the engineering account of the Track I path (version 1)
- [Post-quantum zero-knowledge private transfers](https://qbc.network/blog/post-quantum-zero-knowledge-private-transfers), how the masked-trace construction first shipped
- [zk-STARKs vs zk-SNARKs](https://learn.qbc.network/zk-starks-vs-snarks), a plain-language guide to the proof-system family
