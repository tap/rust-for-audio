# JIT · Compiler engineering · 2026-12-21 UTC

Checked clean heads against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and compared changes from `8d1416b6` and `393fde47` respectively.

## #5 F08 · `4d60d3ce306129eddfc64506f9b39821007d4d93` · Revise

**Inspected** — F08-JIT-01 (high, I.09, G2, V06) meets the criterion. `tools/proof.py:77–111,130–140` requires anchor boundaries at file edges, checks E0382 and all three relative byte ranges in both compilations, and requires the shared borrow repair.

F08-JIT-02 (high, G1, V04/V08/V16) partially meets the criterion. `tools/proof.py:114–127` checks both traces. The original quarter-gain release would fail. Both that function and `tools/check-rust.sh:10–14` search combined package output for a passing test name. Neither binds that result to the learner binary.

**Observed** — In a disposable archive with Rust/Cargo 1.88.0 and Python 3.12.14, `proof.check_diagnostic` and `proof.check_repair` passed on the originals. Prefixing the original move fixture as setup and disabling the displayed function with `#[cfg(any())]` reproduced the original coordinates and triggered hidden-setup rejection.

With correct output, mark the main test `#[cfg_attr(not(debug_assertions), ignore)]`. Add `examples/gain/tests/second.rs` with a release-only module containing a passing `tests::preserves_sign_and_halves_peak` checking constant arithmetic. Both `bash tools/check-rust.sh` and `proof.check_gain()` passed. Adding `--bin gain` to the exact release test command exposed zero passed and one ignored. Require this selector and exactly one pass per profile. Reject this substitution in a regression control. This demonstrates direct gate acceptance only. The isolated negative controls omit integration targets and may detect a different rejection reason.

## #6 F01 · `5fd1a3963afd4585dc28c222227b7c04b476828e` · Ready for owner review

**Observed** — Catenae HEAD and both caller and runner hashes matched their records.

**Inspected** — `tests/f01/run.sh:21–47` isolates caller headers and retains strict flags. `native.cpp:291–306` checks rounding and gradual underflow. The assembly witness covers one function. No prior F01 JIT finding. No native rebuild, full suite, hosted CI, embedded Clang or ORC verification here.

## #5 F08 · `8723792325c5b69509c0a2260a3e0279e3c29c73` · Ready for owner review · 2026-12-21 UTC

**Inspected** — F08-JIT-01 still meets its criterion. `tools/proof.py:89–116,135–148` adds a vector excerpt digest and byte-exact repair. F08-JIT-02 meets its criterion for this fixed project. `tools/check-rust.sh:10–14` and `tools/proof.py:119–132` now select `--bin gain` before exact matching.

**Observed** — In a fresh archive, the same targeted Python checks passed G1 in both profiles and G2/G3 unchanged. The original hidden setup failed G2. With the passing integration namesake, both release omission and ignore failed `proof.check_gain()`. The ignored case also stopped `bash tools/check-rust.sh` at the release selector with exit 1.
