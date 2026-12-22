# Rust follow-up review

2026-12-22 UTC · base [f5eb158](https://github.com/tap/rust-for-audio/commit/f5eb158a58bad62dceef9734aa97baa9efcdd30e)

**Ready for owner review of I.09–12.** Independent Rust, newcomer
and DSP review of the [exercises](../../../foundations/BORROWS.md)
at `dcab669c83c2bdb425816fc65e35d43ee4d5d2a5` and the walkthrough at
`93b162fe57e75877fa0911f4d31e95eb422a0a27`.

- **AUD-I11-SHAPE-01 · Low · addressed.** An oversized destination
  could pass with a weakened length check. The reviewer verified that
  [the instructor test](../../../foundations/answers/check_planes.rs)
  line 7 rejects a four-sample input with six output slots. Tests
  distinguish both directions of mismatch and a write on failure.
- **AUD-I11-RANGE-01 · Low · addressed.** Indexing a range by itself
  gives a slice place. Using its value where a reference was expected
  produced E0308. Lines 126–129 of the walkthrough now teach how to
  borrow the selected region before learners attempt the repair.

Four independent solutions passed. All four starters and four incorrect
edits failed the trace checks. Instructor tests caught seven additional
mutations in debug and optimized builds. The reviewer reproduced E0382
at 6:18, E0502 at 15:16 and E0515 at 4:5 with the associated uses and
checked each repair. The CLI compares output only.

[Full replay](../../../foundations/REPLAY.md#continuous-extension-through-i12)
through I.12 and the C++17 run are author evidence. Independent testing
covered I.09–12 on Linux with Rust 1.88.0 and CPython 3.12.14. No new
human, device or cross-platform trial.

Owner adjudication pending. No new release or licensing decision.
