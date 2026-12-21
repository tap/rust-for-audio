# RFC-0001 · Independent compiler re-review, lens 5

**Ready for owner review** · 2026-12-21 UTC · Candidate `195356c3a63d35ab6d1902e328839ef91ba9b6e6` against `04dacdcc8dae344bd2b2b98859dbc5adda0d2496`.

I checked the seven original counterexamples against the revised acceptance criteria. All seven are addressed in the plan. I found no remaining compiler gap at M0. Owner disposition and execution evidence remain pending for each finding. Locations below are relative to `docs/`.

- AUD-JIT-01 · Addressed. [`FEASIBILITY.md:27–35`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L27-L35) and [`VERIFICATION.md:62`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L62) require two specializations traced through embedded Clang and ORC to invocation, zero external builds on that path, substitution failures and installed-package replay.
- AUD-JIT-02 · Addressed. [`ARCHITECTURE.md:106–108`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L106-L108) and [`VERIFICATION.md:62`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L62), [`79`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L79) isolate same-name exports, audit imports and require worker initialization. Deferred helpers must fail before publication. First-use checks cover admitted callback paths.
- AUD-JIT-03 · Addressed. [`ARCHITECTURE.md:113–117`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L113-L117) and [`FEASIBILITY.md:39–41`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L39-L41) require quiescence and worker destruction before unload. M6 repeats cancellation and shutdown with stateful generated code and rejects unsafe pointer copying. Unproven removal requires bounded retention.
- AUD-JIT-04 · Addressed. [`ARCHITECTURE.md:106–109`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L106-L109) and [`VERIFICATION.md:64`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L64) require full checks on eligible object hits. Reduced CPU features, changed headers or ABI must invalidate reuse. Modulation alone must preserve eligible code and change output as specified.
- AUD-JIT-05 · Addressed. [`ARCHITECTURE.md:121–123`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L121-L123) and [`VERIFICATION.md:52–56`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L52-L56) separate exact rounding and underflow witnesses from waveform tolerances. Inspection must catch prohibited fusion even when the waveform passes.
- AUD-JIT-06 · Addressed. [`ARCHITECTURE.md:80–88`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L80-L88) and [`VERIFICATION.md:66–73`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L66-L73) distinguish cold failure, uninterrupted A, obsolete B after C and independently admitted reference playback. Diagnostics track actual backend and revision.
- AUD-JIT-07 · Addressed. [`CURRICULUM.md:177–181`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L177-L181) and [`VERIFICATION.md:38`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L38) require replay from IV.13 with checked linked fixtures. Optional lowering is unnecessary. Actual Catenae credit requires IV.17 plus IV.21.

## Checks and limits

Bash 5.2.37, Git 2.56.1, coreutils 9.7, findutils 4.10.0. Read all 27 Markdown files. HEAD matched, status was clean and whitespace checks passed.

```sh
git rev-parse HEAD 04dacdc
git status --short
git diff --stat 04dacdc HEAD
git diff --check 04dacdc HEAD
git ls-files -z | xargs -0 cat -n | wc -l
git grep -n 'AUD-JIT-' -- docs/audits/0d07bcd/JIT.md
```

No authorized pins, executable project or device profile here. F01–F08 and V01–V17 remain unexecuted. R5 feasibility still requires installed, stateful live evidence under [`ROADMAP.md:12–18`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ROADMAP.md#L12-L18).
