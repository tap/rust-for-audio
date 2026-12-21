# Verification engineering · 2026-12-21 UTC

Compared both revisions with RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and their earlier PR heads.

## PR #5 · F08 · revise

`4d60d3ce306129eddfc64506f9b39821007d4d93`

**F08-VER-01 · High · R2/R6, V05–06 · partial.** Inspected `tools/proof.py:89–111,130–140`. G2 rejects hidden setup and checks binding, move and primary read in both compilations. A clone alone fails G3. The one-character guarantee remains vulnerable because the comparator counts a specific assignment but replaces every matching right-hand side.

Observed in isolated copies with Rust 1.88.0 and `rustc --edition=2024 --emit=metadata`. After the prints append `let samples = 1; let _other = samples;` inside G2. Add the same lines in G3 with `_other = &samples`. G2 retained E0382 at 6:15, G3 type-checked and the extracted comparison accepted two inserted ampersands. Require exactly one insertion at the reviewed move offset. Reject this pair and retain the original passing repair.

**F08-VER-02 · Medium · R2/R8, V04 · met by inspection.** `tools/check-rust.sh:10–14` and `tools/proof.py:114–125` require the exact named pass in both profiles. Neither release-only omission nor ignore emits that line. `tools/test_proof.py:82–88` exercises both.

**F08-VER-03 · Medium · R6, V16 · met.** `tools/proof.py:169–189` compares all indented lines per heading. Observed the copied baseline PDF pass and Python 3.12.14's `test_swapped_repeated_and_extended_pdf` reject the appended G1 function, swaps and repetition. Inspected rename control at `tools/test_proof.py:54–58`.

## PR #6 · F01 · ready for owner review

`5fd1a3963afd4585dc28c222227b7c04b476828e`

**F01-VER-01 · Medium · R3, V08, II.04 · met by inspection.** `tests/f01/native.cpp:154–200` checks seven distinct dyadic tags bitwise and logs [4,3] and [2,4,1] independently. Replaying three or one leading tags changes the corresponding suffix. Both controls require rejection. Observed matching runner and fixture SHA-256 digests.

No native build, full suite, end-to-end mutated proof or hosted replay performed.

## PR #5 follow-up · ready for owner review · 2026-12-21 UTC

`8723792325c5b69509c0a2260a3e0279e3c29c73`

**F08-VER-01 met.** Isolated Python replay of `tools/proof.py:110–112,143–148` accepted the original pair. The G2 digest and G3 single insertion at byte 66 independently rejected the two-edit example. Only these predicates ran.

**Inspected.** F08-VER-02 remains met. Both runners now select `--bin gain`, excluding namesakes. F08-VER-03 remains met with unchanged PDF checks.
