# Coordinator replay after revision · 2026-12-21 UTC

## Publishing

[Candidate 4d60d3c](https://github.com/tap/rust-for-audio/commit/4d60d3ce306129eddfc64506f9b39821007d4d93) passed [all three hosted jobs](https://github.com/tap/rust-for-audio/actions/runs/50874097217). From a detached worktree with a new target directory and new plot cache on Debian 13 x86-64, Rust 1.88.0 and the provisioned CPython 3.12.14 / mdBook 0.4.52 environment, ran the following from the repository root.

```bash
bash tools/check-rust.sh
python tools/proof.py
python -m unittest discover -s tools -v
```

All passed including 20 tests. Debug and release ran the named test and reproduced the signed half-level peaks. The checks rejected absent and ignored release tests and wrong output. They rejected hidden setup, partial move and clone variants, terminal command drift, misplaced, stale or extended code, a hidden plot and a missing printed caption. Synthetic pre-build markers stayed out of the book. Added assets before recording and later substitutions failed their checks. During development a failed negative test identified a missing diagnostic record on the additional-error path. Moving capture before validation restored the evidence.

Inspected both rendered pages and read the selectable caption via Poppler. Ran the separate rehearsal on a copy with the retained record digest. It accepted the original and rejected a PR identity, stale revision and appended PDF bytes. This was a local dry run on the same host. No publication, authenticated build identity or licensing clearance.

| Output | SHA-256 |
|---|---|
| evidence.json | `9f23149607777e4acf3497600fb675da20a79a6ab45b5724c33ebbf1b72284d4` |
| gain.pdf | `b756664ded47cd515be796ebf4ad95a0c2b5a210d6e8ba761f259ffa8fcd3f38` |
| html/gain.html | `defef54c1dee8a8f748db467c210cfa7b88fd80d82ef6a1c7d831b53de1a457d` |
| html/gain.png | `c1c832bd6a637746db6b37c477bfc76afaa9cad5a8f34597685f0840de63cb92` |

## Native semantics

[Candidate 5fd1a39](https://github.com/tap/rust-for-audio/commit/5fd1a3963afd4585dc28c222227b7c04b476828e) contains the tested runner and caller. From the PR root with the authorized local pin, ran `bash -n tests/f01/run.sh` and `bash tests/f01/run.sh ../catenae-f01`. Also copied both fixture files to a separate directory, placed a conflicting header containing a preprocessor error beside the caller under `catenae/dc_blocker.h` and invoked the copied script. Both native builds exited zero on Debian 13 x86-64 GCC 14.2.0. All eleven hashes in each run matched the revised record.

The observed lengths discriminate [4,3] from [2,4,1]. The seven signed tags matched the original bytes for both schedules and default chunking. Replayed final samples, one-step dry amplitude drift and a shifted wet response all failed comparison as intended. Native inputs and logs remain local. This review grants no distribution or threading authority.

## Final publishing follow-up

Repeated the same three commands offline from a new detached worktree at [8723792](https://github.com/tap/rust-for-audio/commit/8723792325c5b69509c0a2260a3e0279e3c29c73). All 23 tests passed, including a namesake integration target, a second borrow insertion and a boxed array substitution. [Hosted CI](https://github.com/tap/rust-for-audio/actions/runs/50874919857) passed all three jobs. The original and revised output comparisons are scoped to content. PDF bytes can differ across builds.

The HTML chapter retained the checksum above. The final PDF SHA-256 was `99a178483dd01ca717b59106f0c99187f33d96c315c1efbf9921e9f5e0c4e250`. The clean local rehearsal accepted the recorded commit and SHA-256 `948435b5c80d9565d8b7e6ac9666a8f5c68a33680e541f7d990fe0d148c95c65` for evidence.json.
