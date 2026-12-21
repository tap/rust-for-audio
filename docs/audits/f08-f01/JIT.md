# JIT · Compiler engineering review · 2026-12-21 UTC

Verified the two candidate revisions against RFC baseline `b0bd5fff55b6a4db9c4a751f248c625979270ccf`.

- #5 F08 `8d1416b64182c2b4ecb61b4ef440623185b62993` — **revise**
- #6 F01 `393fde476d261b9666bfc52bf60f256cb1e9d413` — **ready for owner review**

Both findings are open and unassigned. Disposition, resolution PR and independent re-review evidence are pending.

In isolated local copies on x86_64-unknown-linux-gnu I ran `bash tools/check-rust.sh`, `python tools/proof.py` and `python -m unittest discover -s tools -v` with Rust and Cargo 1.88.0, CPython 3.12.14 and mdBook 0.4.52. The unchanged candidate passed both profiles, publication and all ten tests. A second copy containing both mutations below also passed the scripts and all ten tests. Neither mutation changed tooling. I did not rerun hosted CI.

## F08-JIT-01 · High · G2 accepts a diagnostic entirely outside the displayed fixture

R1/R2/R8, I.09, G2, V06. In `tools/proof.py:42–75`, the checker compares the primary start to an absolute line and column without checking the extracted anchor bounds. The control in `tools/test_proof.py` moves the error to another line.

In `exercises/ownership/moved.rs`, copy the original file before itself. Replace the first opening anchor with a setup comment and the first closing anchor with `#[cfg(any())]`. The attribute disables the displayed main function in the complete file. The only E0382 now comes from setup at line 6 column 15. The displayed anchor starts at line 9. I also verified that the source and diagnostic checks accepted this case directly. The enclosing compilation can therefore supply the wrong evidence even as the standalone mdBook example fails as expected.

Return anchor bounds from source extraction and compare the complete primary span to the expected use inside that anchor. Require this same-coordinate setup control to fail at G2 while retaining the passing original and repair.

## F08-JIT-02 · High · An ignored release regression passes with wrong output

R2/R8, G1, V04/V08/V16. `tools/check-rust.sh:8–11` accepts Cargo's successful exit when the only test is ignored. `tools/proof.py:78–88` lists tests and checks samples only in debug.

In `examples/gain/src/main.rs`, select half gain under `cfg!(debug_assertions)` and quarter gain otherwise. Add `#[cfg_attr(not(debug_assertions), ignore)]` to the named regression. Release reported zero passed and one ignored. Running the resulting release binary gave peaks of ±0.25. Running the release test executable with `--ignored` failed the assertion.

Require the exact named test to execute and pass once per profile and verify each profile's output. Reject the mutation, a release-only missing test and a skipped test even with correct output. Retain a clean pass for both profiles.

## F01 scope and limitations

I verified the specified Catenae HEAD, inspected `tests/f01/run.sh:21–37` and `native.cpp:254–269`, and initiated the documented local replay with GCC 14.2.0. Its final status was unavailable, so I claim no independent native pass. Assuming the documented trusted local environment, the separate instruction witness, native numerical probes and compiler flags support the narrow test design. The witness checks one function. No claim about embedded Clang, ORC, ABI compatibility or live execution follows. Those remain later gates.
