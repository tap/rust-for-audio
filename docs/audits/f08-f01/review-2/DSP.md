# DSP and real-time re-review · 2026-12-21 UTC

I verified both local heads with `git rev-parse HEAD` and clean status with `git status --short`. I compared each with RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and the previous head listed for each PR using `git diff`.

## PR #5 · F08 · Ready for owner review

Candidate `4d60d3ce306129eddfc64506f9b39821007d4d93` following `8d1416b64182c2b4ecb61b4ef440623185b62993`.

**F08-DSP-01 · Medium · G1, V04–05/V08/V16 · Criterion met in the implementation.** Inspected `tools/check-rust.sh:2,8–14` and `tools/proof.py:114–127`. Both require an exact named success in each profile. The proof independently compares all nine mono inputs and outputs per executable. The extra attenuation in `tools/test_proof.py:82–94` changes only the release program, leaving the unit test intact.

**Observed.** In isolated Python 3.12.14 I called `proof.check_gain()` with simulated Cargo responses. Release omission and ignore each triggered the skipped-test error. Quarter gain triggered the release output error. Restoring half gain passed with +0.5 and −0.5 FS at frames 2 and 6.

## PR #6 · F01 · Ready for owner review

Candidate `5fd1a3963afd4585dc28c222227b7c04b476828e` following `393fde476d261b9666bfc52bf60f256cb1e9d413`.

**F01-DSP-01 · Low · II.04/II.19, V08 · Criterion met in the implementation.** Inspected `tests/f01/README.md:37,50` and `tests/f01/native.cpp:154–201`. A bounded log separates run lengths from identity audio. Each trial clears probe history, requires bitwise preservation and rejects the other schedule.

**Observed.** Independently splitting each call at four frames gave [4,3] for [7] and [2,4,1] for [2,5]. The seven tags peak at 0.875 FS. Replaying the beginning over the last piece changed frames 4–6 and frame 6 respectively.

I ran no native builds, Cargo commands or full Python suite. These offline checks establish no callback timing, queue capacity or transition safety.

## PR #5 follow-up · 2026-12-21 UTC · Ready for owner review

**F08-DSP-01** remains satisfied on inspection of `8723792325c5b69509c0a2260a3e0279e3c29c73`. Both `tools/check-rust.sh:10–14` and `tools/proof.py:119–132` now select `--bin gain` for the named test in both profiles. A namesake integration test cannot supply a missing release result. The new control in `tools/test_proof.py:185–191` targets this substitution. Both nine-frame checks remain intact. No replay in this follow-up.
