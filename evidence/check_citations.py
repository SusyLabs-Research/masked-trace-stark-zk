"""Check that the paper's file:line citations hold in the public artifact repository.

PAPER.md cites the peer-review artifact at commit 21ab871 (now published as
https://github.com/SusyLabs-Research/pq-confidential-stark). This script reads each cited line range
at that commit with `git show` and checks that it contains the text the paper describes.

Usage: python3 evidence/check_citations.py /path/to/pq-confidential-stark [commit]
"""

import subprocess
import sys

# (file, first line, last line, text that must appear in that range, paper section)
CITATIONS = [
    ("masking/src/zk_commit.rs", 34, 43, "TRACE_LEN: usize = 128", "3 trace geometry"),
    ("masking/src/zk_commit.rs", 34, 43, "EXEMPT: usize = 63", "3 trace geometry"),
    ("masking/src/zk_commit.rs", 34, 43, "STATE_WIDTH: usize = 12", "3 trace geometry"),
    ("masking/src/zk_commit.rs", 103, 104, "set_num_transition_exemptions(EXEMPT)", "3"),
    ("masking/src/zk_commit.rs", 203, 207, "BaseElement::new(u64::from_le_bytes(b))", "3 sampler"),
    ("masking/src/zk_commit.rs", 245, 250, "rand_felt()", "3 randomizer injection"),
    ("masking/src/zk_commit.rs", 369, 388, "opts.num_queries() + 2 * ext_degree", "2.2, 5"),
    ("masking/src/zk_commit.rs", 369, 388, "EXEMPT <= TRACE_LEN / 2", "3"),
    ("masking/src/zk_transfer.rs", 289, 294, "rand_felt()", "3, 4.2 L2"),
    ("masking/src/lib.rs", 252, 252, "27 queries, grinding 16", "2.2 stale comment"),
    ("masking/src/lib.rs", 257, 257, "ProofOptions::new(42, 8, 20, FieldExtension::Cubic, 8, 31)", "2.2"),
    ("masking/src/lib.rs", 304, 323, "let ood = 2 * ext_degree;", "3 M1"),
    ("masking/src/lib.rs", 332, 343, "assert_eq!(margin, 14", "3 M1"),
    ("plonky3/src/config.rs", 27, 28, "BinomialExtensionField<Goldilocks, 2>", "2.1"),
    ("plonky3/src/config.rs", 27, 28, "Poseidon2Goldilocks<8>", "2.1"),
    ("plonky3/src/config.rs", 47, 58, "num_queries: 32", "2.1"),
    ("plonky3/src/config.rs", 47, 58, "log_blowup: 3", "2.1"),
    ("plonky3/src/config.rs", 47, 58, "query_proof_of_work_bits: 16", "2.1"),
    ("plonky3/src/config.rs", 67, 67, "fri_params(challenge_mmcs), 4, rng_pcs", "2.1 the open '4'"),
    ("plonky3/src/opening.rs", 30, 30, "TRACE_ROWS: usize = 8", "2.1"),
]


def main():
    repo = sys.argv[1]
    commit = sys.argv[2] if len(sys.argv) > 2 else "21ab871"
    ok = 0
    for f, a, b, text, sec in CITATIONS:
        src = subprocess.run(["git", "-C", repo, "show", f"{commit}:{f}"], capture_output=True,
                             text=True, check=True).stdout.splitlines()
        hit = text in "\n".join(src[a - 1:b])
        ok += hit
        print(f"{'PASS' if hit else 'FAIL'}  {f}:{a}-{b}  [{sec}]  {text}")
    lock = subprocess.run(["git", "-C", repo, "show", f"{commit}:masking/Cargo.lock"],
                          capture_output=True, text=True, check=True).stdout
    w = 'name = "winterfell"\nversion = "0.9.0"' in lock
    ok += w
    print(f"{'PASS' if w else 'FAIL'}  masking/Cargo.lock pins winterfell 0.9.0  [2.2]")
    plock = subprocess.run(["git", "-C", repo, "show", f"{commit}:plonky3/Cargo.lock"],
                           capture_output=True, text=True, check=True).stdout
    p = 'name = "p3-fri"\nversion = "0.6.1"' in plock
    ok += p
    print(f"{'PASS' if p else 'FAIL'}  plonky3/Cargo.lock pins p3-fri 0.6.1  [2.1]")
    total = len(CITATIONS) + 2
    print(f"{ok}/{total} citations hold at {commit}")
    sys.exit(0 if ok == total else 1)


if __name__ == "__main__":
    main()
