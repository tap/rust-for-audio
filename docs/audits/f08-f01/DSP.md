# DSP and real-time review · 2026-12-21 UTC

Verified both heads and compared their trees to RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf`.

- #5 F08 `8d1416b64182c2b4ecb61b4ef440623185b62993` — **revise**
- #6 F01 `393fde476d261b9666bfc52bf60f256cb1e9d413` — **ready for owner review** with a low-severity correction.

Both findings are open and unassigned. No disposition, resolution commit or independent re-review yet.

## F08-DSP-01 · Medium · Release can skip the named gain regression

R2/R6, G1, V04–05/V08/V16. See `tools/check-rust.sh:8–11`, `tools/proof.py:78–88` and `tools/test_proof.py:33–46`. Only debug verifies the named test exists and checks the nine output frames. Cargo succeeds with zero release tests.

In disposable copies of `examples/gain/src/main.rs:4,16`, multiply the existing gain by `if cfg!(debug_assertions) { 1.0 } else { 0.5 }` and gate the tests module with `#[cfg(all(test, debug_assertions))]`. This predicts ±0.25 in release at frames 2 and 6. The Rust script passed with zero release tests, the proof built and all ten Python tests passed. Thus the publishing checks can report success while the selected release profile omits its claimed measurement and implements the wrong level.

Require the named test to run and pass in both profiles. Compare both program outputs against the existing arrays. Close when removing or ignoring just the release test fails, a release-only quarter gain fails independently and restoration passes.

## F01-DSP-01 · Low · Chunk instrumentation exceeds the stated output range

R3, II.04/II.19, V08. `tests/f01/README.md:37,50` places external ports in [−1,1]. In `tests/f01/native.cpp:79,161–174` the bound applies to inputs. The unit-step probe deliberately emits the run length, reaching +4. A reader enforcing the published range on output would reject or clip the very values distinguishing schedules.

Specify the input bound and exempt the instrumentation output with a declared maximum of +4, or scale the step and both predictions by ¼. Close when both schedules fit the documented limits and substituting the other schedule’s trace still fails.

## Checks and scope

On local x86-64 Linux with Rust 1.88.0 the unchanged F08 passed `bash tools/check-rust.sh`, `python tools/proof.py` and `python -m unittest discover -s tools -v`. A preliminary mutated run without the prerequisite build lacked artifacts. The complete replay above included that build. Half gain gives −6.0206 dB and the mono extrema match the plot description.

I verified the authorized F01 pin, inspected the caller and relevant processing and drain contracts, and independently recalculated the FIR trace, feedback decay and mixed-rate delay. The latter gives (19 + 3 + 19 + 1) / 2 = 21 host frames. The feedback prediction ends near −9.99 × 10⁻¹⁰. I started `bash tests/f01/run.sh` locally but could not recover its exit status, so claim no native replay pass. These offline fixtures establish no callback safety, queue capacity, transition timing, general nonfinite handling or other-target arithmetic guarantees. Those remain later gates.
