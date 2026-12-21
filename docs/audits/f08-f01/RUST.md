# Independent Rust review · 2026-12-21 UTC

I verified both heads against RFC main `b0bd5fff55b6a4db9c4a751f248c625979270ccf`. The F01 parent has the same tree as main.

- **#5 F08 · revise** · `8d1416b64182c2b4ecb61b4ef440623185b62993`
- **#6 F01 · ready for owner review** within the Rust lens · `393fde476d261b9666bfc52bf60f256cb1e9d413`

All findings below are open and unassigned. No disposition, resolution PR or independent re-review yet.

## F08-RUST-01 · High · The teaching error can occur entirely outside the displayed code

R1, R2, R8 · I.09–10 · G2 · V06 · `docs/PEDAGOGY.md:32`, `tools/proof.py:42–75`, `tools/test_proof.py:59–62`.

The checker accepts E0382 at a fixed file, line and starting column. It discards the anchor boundaries. The negative control moves the diagnostic down a line, leaving the crucial same-coordinate case untested.

In a disposable copy of `exercises/ownership/moved.rs`, replace line 1 with an ordinary comment and rename the function on line 2 to `setup`. Keep lines 3–7 unchanged. After a blank line, put the original anchor markers around a new main whose only statement calls setup. The complete file still fails at 6:15. Compiling the extracted anchor with `rustc --edition=2024` gives E0425 for the missing function. The publication proof and all ten tests passed. Readers get an unrelated failure while the pipeline awards ownership credit.

Retain the anchor’s byte range and require the full primary span on the expected use within it. For this standalone example also verify the extracted listing independently. Close when the setup-only mutation fails specifically at G2 and the original passes.

## F08-RUST-02 · Medium · A different move and an allocating repair pass together

R1, R2 · I.09–10, I.13 · G2–3 · V06 · `book/volume-1/src/gain.md:38–51`, `tools/proof.py:69–75,91–96`.

In another copy, wrap the G2 vector in a tuple with integer 7 and destructure into `(next, _)` at line 4. In G3 insert a shadowing binding that clones the original vector immediately after borrowing it. Rust now diagnoses a partial move at the same position. The repair allocates another buffer and prints equal values. The proof and all ten tests passed. Neither the promised one-character repair nor the stated ownership lesson survives.

For this pair, check that G3 equals the G2 anchor with only the intended borrow inserted. Pin the expected vector move and use spans or a reviewed diagnostic snapshot. Require rejection of the partial move and added clone separately while retaining the original successful repair.

## Checks and limits

Offline scratch copies used Rust/Cargo 1.88.0, edition 2024, x86_64-unknown-linux-gnu, Python 3.12.14 and mdBook 0.4.52. I ran `bash tools/check-rust.sh`, `python tools/proof.py` and `python -m unittest discover -s tools -v` on the baseline and both mutations. All passed. The original printed rustc commands reproduced E0382 and two matching repaired lines. I treated this as M1 infrastructure. Beginner pacing belongs to M2.

For F01 I checked the upstream pin, fixture digests, shell syntax and ownership scopes in `tests/f01/native.cpp:68–115,177–197`. The spectrum outlives its users. No Rust ABI or transfer claim appears. I did not confirm native replay completion or assess hosted jobs. A future Rust owner must preserve backing storage across moves and destruction under F02 before drawing safety conclusions.
