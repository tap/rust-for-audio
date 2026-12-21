# Independent re-review · 2026-12-21 UTC

**Ready for owner review.** The [original 21 findings](../README.md#finding-register) have proposed resolutions and independent checks. All remain unassigned and pending owner disposition. No automatic approval, license change, release or authorization for threaded use follows.

| Resolution | Scope and evidence |
|---|---|
| [PR #5](https://github.com/tap/rust-for-audio/pull/5) · [4d60d3c](https://github.com/tap/rust-for-audio/commit/4d60d3ce306129eddfc64506f9b39821007d4d93) | First revision addressed input isolation, printed commands, ordered listings, plot and caption, diagnostic spans and both gain profiles. Independent checks found remaining holes in target identity, the moved type and the repair comparison. |
| [PR #5 follow-up](https://github.com/tap/rust-for-audio/commit/8723792325c5b69509c0a2260a3e0279e3c29c73) | Explicitly select the gain binary, pin the reviewed G2 excerpt and permit one byte insertion at its verified move. A namesake integration test, alternate boxed type and second borrow now fail. The affected reviewers added assessments below. |
| [PR #6](https://github.com/tap/rust-for-audio/pull/6) · [5fd1a39](https://github.com/tap/rust-for-audio/commit/5fd1a3963afd4585dc28c222227b7c04b476828e) | Identity audio with bounded instrumentation, seven tags and replay controls, exact dry amplitudes and a caller isolated from sibling headers. Native artifacts remain local. |

## Independent reports by finding

The nine reviewers checked the same initial revisions in separate contexts. Each report maps the IDs below to the relevant lines, criterion and verdict. Read the addenda for the narrower follow-up. The [coordinator replay](REPLAY.md) records full builds separately from inspection and targeted tests.

| Lens | Findings checked | Follow-up |
|---|---|---|
| [Rust](RUST.md) | F08-RUST-01, F08-RUST-02 | Type and one-edit controls rechecked |
| [C++ newcomer](CPP.md) | F08-CPP-01, F08-CPP-02 | Borrow edit rechecked |
| [DSP](DSP.md) | F08-DSP-01, F01-DSP-01 | Binary selection rechecked |
| [Catenae](CAT.md) | F08-CAT-01, F01-CAT-01 | No change to asset isolation or chunk semantics |
| [Compiler](JIT.md) | F08-JIT-01, F08-JIT-02 | Diagnostic and target rechecked |
| [Frontend](UI.md) | F08-UI-01 | Printed plot and caption unchanged |
| [Editing](EDIT.md) | F08-EDIT-01, F08-EDIT-02, F01-EDIT-01, F01-EDIT-02 | Repair rechecked |
| [Verification](VER.md) | F08-VER-01, F08-VER-02, F08-VER-03, F01-VER-01 | Target and single edit rechecked |
| [Supply chain](SEC.md) | F08-SEC-01, F01-SEC-01 | No change to isolation |

**Residual limitation.** An invisible image with zero opacity can retain the expected PDF dimensions. The UI reviewer demonstrated this. Image checks detect omission and the printed caption carries the values. Continue visual review of both pages for V16. The checked render contains both traces. No full accessibility claim.
