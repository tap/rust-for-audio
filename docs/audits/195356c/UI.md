# RFC-0001 · Frontend and systems · Lens 6

**Ready for owner review** with one medium follow-up for owner disposition before M5. Independent review on 2026-12-21 UTC of `195356c3a63d35ab6d1902e328839ef91ba9b6e6` against `04dacdcc8dae344bd2b2b98859dbc5adda0d2496`. Paths below are relative to `docs/`. All six original findings remain open for adjudication and execution evidence.

- AUD-UI-01 · Addressed in plan. [`ARCHITECTURE.md:29–38`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L29-L38), [`FEASIBILITY.md:51`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L51) and [`VERIFICATION.md:87`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L87) require packaged caller checks, malformed input and denied recording or file access with zero side effects.
- AUD-UI-02 · Addressed in plan. [`ARCHITECTURE.md:58–60`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L58-L60) and [`VERIFICATION.md:66–73`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L66-L73), [`83–86`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L83-L86) cover slot reuse, stale replies, undo, reload, failed edits and a successful current write. M6 adds delayed compilation.
- AUD-UI-03 · Addressed in plan. [`ARCHITECTURE.md:9–25`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L9-L25) and [`VERIFICATION.md:85`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L85) separate grouped text with fresh IDs from exact session identity. M5 and IV.04 test reordered siblings, illegal moves and layout changes.
- AUD-UI-04 · Addressed in plan. [`FEASIBILITY.md:53`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L53) and [`VERIFICATION.md:88`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L88) double renderer stalls, bound pending work and check restart freshness and control delay under audio load.
- AUD-UI-05 · Addressed in plan. [`ARCHITECTURE.md:62`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L62) and [`VERIFICATION.md:89`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L89) require nested keyboard and screen-reader repair, focus recovery, measurement units and pointer equivalence.
- AUD-UI-06 · Addressed in plan. [`ARCHITECTURE.md:7`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L7) and [`VERIFICATION.md:33–38`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L33-L38) require independent M5/M6 editor and headless runs with separate linkage records.

## AUD-UI-07 · Medium · Open, unassigned

R2/R4/R5, III.20/24–25, IV.28. [`ARCHITECTURE.md:58–62`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L58-L62) and [`VERIFICATION.md:83–88`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L83-L88) leave probe attribution across same-stream swaps unspecified. Hypothetically, a delayed A measurement could appear against B after a swap without changing epoch or rate. Bind samples to audible generation and probe node/port. Clear or explicitly label prior readings. At M5 and M6 delay A’s reply until B is confirmed. Require zero A readings attributed to B and one correct B reading.

## Checks and limits

Bash 5.2.37, Git 2.56.1, coreutils 9.7. Reviewed all 27 tracked Markdown files. These checks passed with matching HEAD, clean status, no whitespace errors and six matching finding IDs.

```bash
git rev-parse HEAD
git status --short
git ls-files | wc -l
git diff --check 04dacdc..HEAD
git grep -n -e 'AUD-UI-' docs/audits/AUDIT_REGISTER.md
git grep -n '^## AUD-UI-' docs/audits/0d07bcd/UI.md
```

Assumed untrusted inputs and an independent III baseline. No pinned runtime, devices or fixtures in this draft. F01–08 and V01–17 remain unexecuted, including packaging, performance and assistive technology checks.

## Addendum · 2026-12-21 UTC · AUD-UI-07

**Addressed in plan. Ready for owner review** at `db5402190791b1ea21156ed132539d69740de87a`. [`ARCHITECTURE.md:64`](https://github.com/tap/rust-for-audio/blob/db5402190791b1ea21156ed132539d69740de87a/docs/ARCHITECTURE.md#L64) binds generation, node and port from acquisition through display, resets analysis and labels fades. [`VERIFICATION.md:89`](https://github.com/tap/rust-for-audio/blob/db5402190791b1ea21156ed132539d69740de87a/docs/VERIFICATION.md#L89) requires delayed frames and analysis across same-stream swaps, including unchanged ports, zero misattributions or mixed windows and a successful B update.

Git 2.56.1. `git rev-parse HEAD HEAD^` confirmed the candidate and prior review commit. `git diff HEAD^ HEAD` and `git grep -n -E 'Bind each probe|delay a probe' HEAD -- docs` confirmed both changes. `git diff --check HEAD^ HEAD` and `git status --short` were clean. Static review only. M5/M6 runtime evidence and owner adjudication remain pending.
