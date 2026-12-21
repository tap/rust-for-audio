# Independent Rust re-review · 2026-12-21 UTC

## PR #5 F08 · revise

`4d60d3ce306129eddfc64506f9b39821007d4d93` compared with `8d1416b64182c2b4ecb61b4ef440623185b62993`

**F08-RUST-01 · High · criterion met.** Inspected `tools/proof.py` lines 77–111. G2 requires outermost anchors and checks all three E0382 spans relative to the displayed text in both the complete and extracted programs. Observed the original pass and the same-coordinate setup fail at G2 as required by V06.

**F08-RUST-02 · Medium · criterion partly met.** Observed separate rejection of partial moves and repair-only clones. However, `tools/proof.py` lines 97–105 discard the type label and lines 136–140 replace every matching assignment. This leaves two ways to contradict `book/volume-1/src/gain.md` lines 28–53 (I.09–10). Each independently passed `check_sources()`, `check_diagnostic()` and `check_repair()` in scratch copies.

- Replace `= vec![0.5_f32, -0.5]` with `=Box::new([0.5,-0.5])` in both fixtures. Rust reports `Box<[f64; 2]>` while preserving every checked span.
- Append `let _again = samples;` inside G2 after the prints and `let _again = &samples;` in G3. The repair now inserts two borrows.

Pin the reviewed G2 excerpt or its digest and compare G3 with exactly one insertion at the checked move. Require both mutations to fail while retaining the original pair.

## PR #6 F01 · ready for owner review within this lens

`5fd1a3963afd4585dc28c222227b7c04b476828e` compared with `393fde476d261b9666bfc52bf60f256cb1e9d413`

Inspected `tests/f01/native.cpp` lines 68–116 and 154–223. The local trace outlives synchronous stage copies. Spectrum storage outlives both renders and graph destruction. Rust ownership and transfer evidence remain due under F02/F05. No prior Rust finding.

## Scope

Offline Python 3.12.14 and rustc 1.88.0, edition 2024. Ran the three targeted `PublishingTests` at `tools/test_proof.py` lines 96–115 plus the probes above. No full publishing replay, native build or hosted checks.

## PR #5 follow-up · 2026-12-21 UTC · ready for owner review within this lens

`8723792325c5b69509c0a2260a3e0279e3c29c73`

**F08-RUST-01 and F08-RUST-02 · criteria met.** Inspected `tools/proof.py` lines 107–116 and 141–148. G2 pins the excerpt digest. G3 checks one insertion at byte 66. Observed five targeted ownership tests pass offline. Replayed both exact counterexamples above. G2 rejected both and G3 independently rejected the double edit. The original pair passed.
