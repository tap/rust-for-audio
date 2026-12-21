# RFC-0001 · Technical editor · Independent re-review

**Ready for owner review** of the revised plan. Lens 7, 2026-12-21 UTC. Candidate `195356c3a63d35ab6d1902e328839ef91ba9b6e6` against `04dacdcc8dae344bd2b2b98859dbc5adda0d2496`.

I traced the original counterexamples in `docs/audits/0d07bcd/EDIT.md` against the new rules. I assumed an experienced C++ DSP engineer starting without Rust, and readers of later volumes meeting their declared prerequisites. All five findings remain open and unassigned pending owner disposition and evidence at the named milestones. I found no remaining gap in the editorial acceptance criteria.

- **AUD-EDIT-01 · High · Addressed in plan.** [`docs/PEDAGOGY.md:40–48`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L40-L48) and [`docs/CURRICULUM.md:42–52`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/CURRICULUM.md#L42-L52) supply vectors and receivers before assessed edits. M2 records independent attempts, help and retests. M3 repeats I.01–18 continuously.
- **AUD-EDIT-02 · High · Addressed in plan.** [`docs/ROADMAP.md:20`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ROADMAP.md#L20) and [`docs/PEDAGOGY.md:54–63`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L54-L63) require fresh M3–M6 replays with tagged books, starting data and capstone checks. Omitting IV’s reference expression fails before compiler work.
- **AUD-EDIT-03 · Medium · Addressed in plan.** [`docs/PEDAGOGY.md:30`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L30) and [`docs/VERIFICATION.md:44`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L44) require deriving success from the prompt and starter and applying identical checks to the starter, a plausible wrong edit and the solution. Returning correct samples while leaving the original unchanged fails I.10.
- **AUD-EDIT-04 · Medium · Addressed in plan.** [`docs/PEDAGOGY.md:9–20`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L9-L20), [`32`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L32) assigns distinct setup, borrowing, keyboard and transition failures to I.01, I.10, III.11 and IV.30. Compiler claims require verified fixtures.
- **AUD-EDIT-05 · Medium · Addressed in plan.** [`docs/PEDAGOGY.md:50`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/PEDAGOGY.md#L50) and [`docs/ROADMAP.md:11`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ROADMAP.md#L11), [`56`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ROADMAP.md#L56) separate F07 performance from a web newcomer’s III.01–03 trial before M5 expansion. Require rejection handling and an unaided second edit.

Read all 27 tracked Markdown files. The tree was clean, whitespace passed and all 110 lesson IDs retained their order. Checks ran at repository root with Bash 5.2.37, Git 2.56.1, GNU sed 4.9, diffutils 3.10 and coreutils 9.7.

```bash
git rev-parse HEAD 04dacdc && git status --short && git diff --check 04dacdc HEAD && git ls-files | wc -l
diff <(git show 04dacdc:docs/CURRICULUM.md | sed -nE 's/^\| ([IV]+\.[0-9]+) \|.*/\1/p') <(sed -nE 's/^\| ([IV]+\.[0-9]+) \|.*/\1/p' docs/CURRICULUM.md) && sed -nE 's/^\| ([IV]+\.[0-9]+) \|.*/\1/p' docs/CURRICULUM.md | wc -l
```

No manuscript, fixtures or release available. No learner trial, spike or V01–V17 execution. Pacing and standalone usability remain unmeasured.
