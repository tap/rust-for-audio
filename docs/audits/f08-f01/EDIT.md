# Technical editor review · EDIT · 2026-12-21 UTC

| Candidate | Verified HEAD | Verdict |
|---|---|---|
| #5 F08 | `8d1416b64182c2b4ecb61b4ef440623185b62993` | revise |
| #6 F01 | `393fde476d261b9666bfc52bf60f256cb1e9d413` | revise |

Compared clean trees against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf`. F01’s merge base has the same tree as that RFC. I treated F08 as an unnumbered publishing sample and F01 as local evidence only. All findings are open and unassigned, with disposition, resolution PR and independent re-review pending.

## F08-EDIT-01 · Medium · Printed commands can drift from the replay

R2/R6, M1, V04–05/V16, G1. `book/volume-1/src/gain.md:15–20`, `tools/proof.py:42–51,78–86,114–128,141–151`.

In an isolated archive I changed only the printed test selector from `-p gain` to `-p missing`. Cargo rejected that printed command offline. The source check passed, HTML retained all expected blocks and matching Rust text, and PDF comparison passed with the broken command visibly present in extracted text. The proof runs its own hard-coded selector. A reader can therefore fail before evaluating the changed gain while the publishing checks still accept the instructions.

Bind the three shell blocks to the reviewed replay commands. Require source and both exported forms to agree. Close when the original passes and the selector mutation fails by G1 command ID, even with unchanged Rust.

## F08-EDIT-02 · Medium · The repair check loses the ownership constraint

R1/R2, M1, V06, G2–3. `book/volume-1/src/gain.md:40–51`, `tools/proof.py:91–96`.

Replacing the shared borrow with a vector clone passed source validation and Rust type checking. The clone owns separate storage, yet both debug prints have the same values. By inspection, those prints are the entire runtime acceptance criterion. That substitution would contradict both the task and its worked explanation. The checked-in repair itself is correct.

For this fixed pair compare the two anchored bodies with exactly the documented borrow insertion permitted. Keep the compile and output checks. Require a clone substitution to fail specifically for violating the repair constraint.

## F01-EDIT-01 · Medium · The stated port range excludes a passing trace

R3, F01/V08, II.04. `tests/f01/README.md:35–37,50`, `tests/f01/native.cpp:79,161–174`.

The common contract bounds external samples to ±1. Only inputs receive that check. In the seven-frame chunk probe the expected output starts at 4 and ends at 3. Applying the stated bound to output would reject the documented success case. Specify the input domain separately and label these outputs as instrumentation encoding piece lengths. Close when both schedules can be reconstructed without clipping or violating the declared range.

## F01-EDIT-02 · Low · Exact tag checks have an undocumented exception

R3, F01/V08, II.03/06. `tests/f01/README.md:45,55`, `tests/f01/native.cpp:36–41,220–222,238–239`.

The mixed-rate comparison applies the converter tolerance to both channels, including the dry dyadic impulse. The next binary32 value below 0.5 differs by about 2.98 × 10⁻⁸, within the comparator's 2 × 10⁻⁷ allowance. Readers cannot infer whether the promised exact tag check applies here. Separate the dry comparison or state the exception. Close when a one-step dry amplitude change has the documented outcome and the wet shift still fails.

## Checks and limits

Used Git revision and tree comparisons, checked F01 fixture hashes and local dependency HEAD, and traced the native assertions statically. F08 used Python 3.12.14, mdBook 0.4.52, the proof’s rendering functions with supplied plot data, Cargo offline and Rust 1.88.0 metadata-only compilation. No native builds, clone execution, full CI or release run. Beginner pacing and independent volume replay remain later gates.
