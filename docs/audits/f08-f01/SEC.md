# SEC · Security and supply chain · 2026-12-21 UTC

Independent review against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf`. Verified clean candidate checkouts and HEADs.

- #5 F08 `8d1416b64182c2b4ecb61b4ef440623185b62993` — **revise**.
- #6 F01 `393fde476d261b9666bfc52bf60f256cb1e9d413` — **revise**.

Both findings are open and unassigned. No disposition, fix commit or independent re-review yet.

## F08-SEC-01 · High · The build can record a local-only file as approved output

R6–7, F08, V16–17, G1–3. See `tools/proof.py:152–169`, `tools/rehearse.py:12–26`, `tools/test_gate.py:29–52` and `.gitignore:3`.

In an isolated candidate checkout, I ran `python tools/proof.py` successfully, then put a harmless text marker at `book/volume-1/src/__pycache__/local-only.so` and repeated the build. Git ignored this path. The second proof passed with `dirty=false` and listed `html/__pycache__/local-only.so` in the output digests. The input list uses tracked files only. By inspection, the verifier accepts whatever regular files match that build record. The existing negative tests add files after the record is sealed.

This leaves the synthetic V17 exclusion test incomplete. An independently retained digest preserves the unintended inclusion. No disclosure or deployment occurred.

Build from an isolated export of approved inputs and check the generated tree against a separately reviewed asset list before recording it. Require a clean proof to pass, the pre-build marker to be excluded or rejected, an unapproved file introduced before sealing to fail, and the existing post-build substitutions to keep failing.

## F01-SEC-01 · Medium · Caller headers can come from outside the verified archive

R3, R7, F01, V13/V17, II.01–08. See `tests/f01/native.cpp:12–20`, `tests/f01/run.sh:21–33` and the README reproduction instructions.

The archive check covers the upstream tree. The compiler reads the caller in the project checkout and resolves quoted headers beside it first. In a disposable copy I put empty stand-ins for `catenae/dc_blocker.h` under both `tests/f01` and `build/include`. GCC 14.2.0 with `-std=c++17 -MM -MG -Ibuild/include tests/f01/native.cpp` selected the former. A stale sibling header could change the measured implementation while both the upstream archive and caller digests still match. I found no such header in the candidate.

Copy the caller alone into the private work directory or use angle includes with the verified directory first. Repeat the duplicate-header control and confirm all Catenae dependencies resolve under the verified build tree. Require the original local fixtures to pass.

### Scope and limits

I assumed authorized local access and trusted tools. Both F08 gate unit tests passed under CPython 3.12.14. Workflow review found read-only contents access, pinned checkout without persisted credentials and no deployment or artifact transfer. I did not inspect hosted settings or certify redistribution. F01 pin, script and caller hashes matched, Bash syntax passed and the CI guard exited 2. I exclude the concurrent native replay from evidence because the header control shared its scratch copy. FFI, JIT and live ownership remain later gates.
