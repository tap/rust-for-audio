# M2 independent Rust review

**Revise** · 07c96a6611c5d95f582f847b556eb7020558ad94 · 2026-12-21 UTC

From the prompts and starters alone I expected A to compute `0.250` from quarter gain at π/2, B1 to produce 960 frames of a 12 kHz tone at 48 kHz sample rate with peak 2048 after directory repair, and B2 to lend the same vector exclusively for one signed multiplication per element. C should retain each receiver’s updated state independently, yielding 0.125, 0.09375, 0.0703125 and −0.072265625. The worked implementations agree. The C++ reference binding and guarded move comparison is sound. The ownership checker examines caller values and storage.

- **RL1 high · I.09–10 V06**. `pilot/run.py` lines 71–78 match error code and primary file and line only. A different shared use keeping the borrow alive would go unnoticed. Require the intended primary range, original borrow and later use in `guide/alias.rs`, and compile minimally repaired twins of both failures under identical flags. Demonstrate rejection of a displaced conflict and a broken repair.
- **RL2 medium · I.03**. The unchanged `pilot/guide/sample.rs` passes `pilot/run.py` lines 49–51 by computing half gain at π/6. Extend `pilot/solutions/README.md` A to require inspection of the imported constant, angle and gain. Score the guided expression as incorrect even with matching output.
- **RL3 medium · I.18**. `pilot/checks/pole.rs` lines 11–13 use dot calls. A correct inherent method can hide an unchanged pass-through trait implementation. Call `Stage::tick` explicitly and verify that counterexample fails.
- **RL4 medium · I.06–10**. `pilot/README.md` lines 74–84 teach explicit dereferencing without explaining why indexing through the parameter works directly. Explain automatic dereferencing, binding mutability versus referent access, and the implicit unit return. Require an unaided explanation of why `mut samples` alone loses caller ownership.

Static inspection only. No compilation, harness execution or participant trial. Pacing remains unverified.

## Re-review · f12cd6707574573aafb0f249dfacab01f3ec1996 · 2026-12-21 UTC

**Ready for owner review on these four findings by inspection.**

- **RL1**. `pilot/run.py` now checks diagnostic ranges and roles. The alias offsets select `&a`, `&mut a` and `{view:?}`. Both repairs reuse the compiler arguments and check output. Controls displace the use and undo each repair.
- **RL2**. `pilot/guide/sample.rs` now predicts `0.125`. The debrief requires inspection of the import, angle and gain.
- **RL3**. `pilot/checks/pole.rs` invokes `Stage::tick` explicitly. The harness includes the shadowing counterexample.
- **RL4**. Borrowing practice in `pilot/README.md` and `guide/lend.rs` explain automatic indexing, binding mutability and unit. B2 asks why the by-value parameter moves ownership.

No builds or trials performed. Compiler replay and independent learner evidence remain separate.
