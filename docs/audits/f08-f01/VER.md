# VER · Verification engineering · 2026-12-21 UTC

Verified both heads against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf`.

- #5 F08 `8d1416b64182c2b4ecb61b4ef440623185b62993` — **revise**.
- #6 F01 `393fde476d261b9666bfc52bf60f256cb1e9d413` — **revise**.

All findings open and unassigned. No disposition, resolution commit or independent re-review yet.

## F08-VER-01 · High · Hidden setup can satisfy the diagnostic check

R2/R6, V05–06, G2–3. `tools/proof.py:42–75,91–96` checks an absolute file position independently of the displayed anchor. I replaced the opening marker on line 1 of `moved.rs` with a comment, kept the original main function as setup and put the marker pair around a new function after main. Immediately before the opening marker I placed `#[cfg(any())]`. The displayed function assigns false to an i32. The full fixture still yields E0382 at 6:15 in setup. The printed listing fails for a type mismatch. Rust checks, proof and all ten tests passed with the original G3. This defeats the explicit F08 setup-only rejection criterion.

Resolve primary spans inside the displayed range and check the intended moved binding and read. Require G3 to differ only by the reviewed borrow edit. Close when this mutation fails specifically at G2, an unrelated passing repair fails at G3 and the original pair passes.

## F08-VER-02 · Medium · Release regression can silently skip

R2/R8, V04, G1. `tools/check-rust.sh:8–11` accepts successful process exit. `tools/proof.py:78–86` checks only debug behavior. Adding `#[cfg_attr(not(debug_assertions), ignore)]` to the named test produced zero passed and one ignored in release. The script, proof and ten tests passed. Require an exact named pass in both profiles. Close when release-only ignore and conditional removal both fail despite a passing debug run.

## F08-VER-03 · Medium · PDF checking accepts extra executable lines

R6, V16, G1. `tools/proof.py:114–128` searches for a contiguous subsequence. In the second experiment I also built an accepted PDF with `pub fn previous() {}` appended inside G1. By inspection, restoring the original source leaves its entire normalized listing as a matching prefix of the stale block. Compare full bounded blocks. Require G1 rejection for this deletion as well as the existing rename control.

## F01-VER-01 · Medium · Chunk lengths cannot identify replayed samples

R3, V08, II.04. `tests/f01/native.cpp:153–175` uses identical samples throughout both schedules. By inspection, replacing the final three inputs of the seven-frame call with its first three preserves every expected value. This loses the remainder while passing the chunk test. The separate steady reset control exercises a different adapter. Use distinct dyadic frame tags scaled to keep the output within the stated range. Close when both valid schedules pass and replaying earlier samples in either short final piece fails.

## Checks and limits

Offline scratch copies on x86-64 Linux with Rust 1.88.0, Python 3.12.14 and mdBook 0.4.52. Baseline and both altered copies passed `bash tools/check-rust.sh`, `python tools/proof.py` and `python -m unittest discover -s tools -v`. Verified F01 pin and fixture hashes. Started `bash tests/f01/run.sh` with the authorized pin under GCC 14.2.0. No native replay outcome claimed. No hosted, distribution, hardware or later bridge conclusions.
