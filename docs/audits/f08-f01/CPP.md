# C++ engineer approaching Rust and Cargo for the first time

Reviewed 2026-12-21 UTC against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf`. Verified both clean heads and compared their trees to the RFC.

- **#5 F08 · revise** · `8d1416b64182c2b4ecb61b4ef440623185b62993`
- **#6 F01 · ready for owner review** · `393fde476d261b9666bfc52bf60f256cb1e9d413`

Findings are open and unassigned. Disposition, resolution commit and independent re-review are pending.

## F08-CPP-01 · High · A setup error can earn credit for a different displayed failure

R1, R2, R8 · F08, V05–06 · G2, future I.09. See `docs/PEDAGOGY.md` under Exercise evidence, `tools/proof.py:42–75` and `tools/test_proof.py:59–62`.

I moved the original failing function outside the anchor, renaming it `setup` and adding a comment on line 2 to preserve the final print at line 6 column 15. Inside the anchor I used the borrowed G3 body with a call to `setup()` first. The file produced exactly one E0382 in setup. The displayed code alone produced E0425 for the missing function. Both `proof.check_sources()` and `proof.check_diagnostic()` accepted this. So did `mdbook test book/volume-1`, which saw a failing example.

A reader copying the book cannot reproduce the move error. The present negative test shifts a line number, leaving this explicit F08 case uncovered. Bind the compiler span to the actual anchor extent and intended use. For this complete listing, also compile the extracted anchor with identical settings. Require the original pair to pass and this same-coordinate setup case to fail specifically at G2.

## F08-CPP-02 · Low · Output alone cannot identify the shared borrow

R1, R2 · V06 · G2–3, future I.09–10. See `book/volume-1/src/gain.md:38–51`, `tools/proof.py:91–96` and `tools/test_proof.py:76–79`.

Rustc itself suggested cloning. Replacing `&samples` with `samples.clone()` in G3 passed the source, repair and mdBook checks I ran despite allocating a second vector. This is **only a result for those checks**. The broken-repair unit test requires the original literal and would catch that edit indirectly. Explicitly compare the two anchored bodies allowing just the promised insertion of `&`. Require an allocating clone to fail that comparison while the supplied pair passes.

## Replay and limits

In an isolated archive with provisioned Rust and Cargo 1.88.0 on x86-64 Linux, I replayed the Bash commands in `gain.md:17–20,34–36,46–49` offline. Changing only the multiplier to 0.25 failed the named test and restoring 0.5 passed. G2 produced E0382 and G3 printed the expected pair. I used Python 3.12.14 and mdBook 0.4.52 for the targeted mutations. No full publication, CI or learner pilot ran. Slice and iteration prerequisites belong to M2.

For F01 I assumed an authorized local investigator. I checked the pin, fixture hashes, replay instructions, C++ buffer ownership and schedule assertions. In a disposable copy, `bash -n tests/f01/run.sh` passed and the CI and wrong-pin guards exited 2 and 1 respectively. No native build ran. Native results remain author-reported. Rust bridge instruction and independent reader access are later gates.
