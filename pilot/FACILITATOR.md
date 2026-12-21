# M2 facilitator record

**Prepared for an independent human trial.** Begin with the [reader guide](README.md) and a blank [record](TRIAL.md). The materials use three replacement snapshots for I.03, I.09–10 and I.18. Do not show worked solutions, checks or review predictions before the attempt. The anonymous sheet remains blank until a C++ DSP engineer new to Rust actually participates. No AI review counts as that participant. Owner pacing acceptance and continuous Volume I coverage remain open.

## Automated evidence

2026-12-21 UTC, final replay at [cf9ffb7](https://github.com/tap/rust-for-audio/commit/cf9ffb793407fa542a25868e3e6847f4a7886d1c). Local offline replay on Debian 13 x86-64 with preinstalled Rust 1.88.0, edition 2024, CPython 3.12.14 and GCC 14.2.0. R1–2, R6, V01–06 and V08 within the pilot only. No third-party crates, native DSP inputs or audio device required.

```bash
rustfmt --edition 2024 --check --config skip_children=true pilot/{checks,starter,guide,solutions}/*.rs
python3 pilot/run.py verify
```

The first format attempt followed module paths in the stored snapshots and failed because the writer is supplied separately. Format each source explicitly, including the helper. Compile with the helper alongside the learner’s file. The replay command and formatting now pass. The PR runs both in its Rust job. Separately replayed the reader commands from a fresh Cargo project, including the intended compile errors and a corrected alias order. The checker also ran both repairs and confirmed the intended spans for the original errors. Initial installation and IDE behavior were outside this replay.

| Task | Starter and wrong attempt | Passing evidence |
|---|---|---|
| A | Zero and eighth gain both fail. The guide prints 0.125. | The learner expression prints 0.250. Require manual explanation and source inspection to exclude a literal. |
| B1 | Original duration fails. Correct duration with the old gain fails. Missing output directory and attempted overwrite fail without replacing prior bytes. | The changed trace matches every signed PCM16 value over 960 frames. |
| B2 | A by-value parameter fails the caller signature. Taking the absolute factor fails on the second gain. | The caller sees changed samples, unchanged allocation address and acceptance of an empty buffer. Inspect the source too. |
| C | Pass-through, accumulation without feedback subtraction and a correct inherent method hiding a wrong trait all fail. | Trait calls on independent instances match the four-sample prediction and stored state. |

Use the [debrief](solutions/README.md) only after answers are recorded. These are behavioral checks on trusted local exercises. They cannot prove every possible implementation or substitute for an explanation. Do not run unreviewed third-party submissions. This pilot is outside the published book. No public release is proposed.

## Independent reviews

See the [Rust](pilot-lang.md), [DSP](pilot-audio.md) and [newcomer](pilot-new.md) records. The original findings refer to the first snapshot. Revisions explain indexing and borrowing, demonstrate field mutation, separate the example and task values, and test diagnostic spans, explicit trait dispatch and WAV file protection. The last pass aligned the guided literal with its explanation and verified the receiver counter’s fifth line.
