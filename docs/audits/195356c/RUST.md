# RFC-0001 · Independent Rust re-review

**Ready for owner review** · Lens 1 · 2026-12-21 UTC

Candidate `195356c3a63d35ab6d1902e328839ef91ba9b6e6` compared with `04dacdcc8dae344bd2b2b98859dbc5adda0d2496`. I reviewed all 27 tracked Markdown files against the original criteria in `docs/audits/0d07bcd/RUST.md`. I assumed expert C++ readers new to Rust, provisional edition 2024 and no established Catenae thread guarantees. All five findings remain open for owner disposition. I found no remaining Rust gap in the plan.

- **AUD-RUST-01 · High · Addressed in plan.** [`docs/ARCHITECTURE.md:100`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L100), [`docs/FEASIBILITY.md:21–23`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L21-L23), [`39–41`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L39-L41), [`docs/CURRICULUM.md:87`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L87) require independent F02/F05 review, positive and negative transfer and sharing tests including inferred traits, and real-owner traces through processing, cancellation, retirement and shutdown. An integer handle could infer Send despite destructor affinity. Without proof the owner stays confined offline.
- **AUD-RUST-02 · Medium · Addressed in plan.** [`docs/PEDAGOGY.md:24–26`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L24-L26), [`45`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L45) separates the C++ cast, construction and guarded access. M2 tests Copy, moved reads, reassignment and borrowing. I.13 checks sibling access, rejected whole-value use and Drop restrictions.
- **AUD-RUST-03 · Medium · Addressed in plan.** [`docs/CURRICULUM.md:27–30`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L27-L30), [`52`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L52), [`docs/PEDAGOGY.md:26`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L26), [`48`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L48) trace three concrete element types and source reuse at I.17. I.20 tests a constrained helper and rejected mismatch after traits and generics.
- **AUD-RUST-04 · Medium · Addressed in plan.** [`docs/CURRICULUM.md:34`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L34), [`83`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L83), [`docs/VERIFICATION.md:33–36`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L33-L36) cover cfg, feature unification, pinned isolated embedded and host builds, rejection of a planted std dependency and an allocator-free link.
- **AUD-RUST-05 · Medium · Addressed in plan.** [`docs/PEDAGOGY.md:32`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L32), [`docs/VERIFICATION.md:46`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L46) require the teaching span and conflicting uses, reject setup-only and unrelated failures, and retain F08 outcomes including a passing repair under identical settings.

## Checks and limits

Bash 5.2.37(1), Git 2.56.1, GNU coreutils 9.7. From the repository root, HEAD matched, status was empty and the revision whitespace check passed.

```bash
git rev-parse HEAD
git rev-parse 04dacdc
git ls-files | wc -l
git diff --stat 04dacdc
git diff --check 04dacdc HEAD
git --no-optional-locks status --porcelain
command -v rustc cargo mdbook
```

None of those three executables resolved. V01–V17 and F01–F08 remain unexecuted. This draft has no pinned projects, native sources, learner fixtures or release artifacts. No upstream or runtime behavior was verified.
