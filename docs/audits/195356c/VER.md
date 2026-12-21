# RFC-0001 verification re-review · Lens 8

**Ready for owner review** · 2026-12-21 UTC · Independent verification engineer. Candidate `195356c3a63d35ab6d1902e328839ef91ba9b6e6` against `04dacdcc8dae344bd2b2b98859dbc5adda0d2496`.

I compared the six counterexamples and closure criteria in `docs/audits/0d07bcd/VER.md` with the revised gates. Each now has a distinguishing test. I found no remaining design gap in this set. All six remain open for owner adjudication and execution evidence. Locations below refer to the candidate.

- **AUD-VER-01 · High · Addressed in plan.** [`docs/VERIFICATION.md:93–95`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L93-L95) requires a final result even after upstream failure. M1 simulates shared pin changes, missing, skipped, cancelled, failed and mismatched jobs, then repeats with real matrices.
- **AUD-VER-02 · High · Addressed in plan.** [`docs/VERIFICATION.md:62–73`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L62-L73) and [`docs/FEASIBILITY.md:27–29`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L27-L29) require F03 invocation evidence per output. Matching samples cannot rescue failed lookup or a stale or interpreted substitute. M6 checks audible continuity and error attribution separately.
- **AUD-VER-03 · Medium · Addressed in plan.** [`docs/VERIFICATION.md:42–48`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L42-L48) binds each listing to an independent manifest and tested target. F08 compares both exports and rejects swapped anchors, missing tests and stale PDFs by listing.
- **AUD-VER-04 · Medium · Addressed in plan.** [`docs/VERIFICATION.md:46`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L46) requires a pinned primary category and span plus passing repair. F08 rejects unexpected success, misplaced or additional errors and broken repairs.
- **AUD-VER-05 · Medium · Addressed in plan.** [`docs/VERIFICATION.md:52–55`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L52-L55) derives expected traces before production routing. F01–03 use asymmetric impulses and delayed continuation to expose a shared channel swap or one-frame shift.
- **AUD-VER-06 · Medium · Addressed in plan.** [`docs/VERIFICATION.md:79`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L79) and [`docs/ROADMAP.md:10`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ROADMAP.md#L10) require fresh F06 qualification per live profile. Empty transition evidence, profile mismatch and known budget overruns fail the corresponding claims. Missing telemetry stays unknown.

## Checks and limits

Read all 27 tracked Markdown files. Bash 5.2.37, Git 2.56.1 and GNU coreutils 9.7. From the candidate checkout, HEAD matched, status and whitespace checks were clean. Counts were six register rows and 17 verification rows.

```bash
git rev-parse 04dacdc HEAD
git status --short
git diff --check 04dacdc HEAD
git diff 04dacdc HEAD -- docs/VERIFICATION.md
git ls-files | wc -l
git grep -cE '^\| \[AUD-VER-' HEAD -- docs/audits/AUDIT_REGISTER.md
git grep -cE '^\| V[0-9]{2} ' HEAD -- docs/VERIFICATION.md
```

Targets, budgets and permissions remain provisional. No workflow, executable project, book export or hardware evidence was available. No V01–V17 execution, external checks or feasibility experiments.
