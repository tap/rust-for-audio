# Catenae specialist review · CAT · 2026-12-21 UTC

| Candidate | Verified commit | Verdict |
|---|---|---|
| #5 F08 | `8d1416b64182c2b4ecb61b4ef440623185b62993` | revise |
| #6 F01 | `393fde476d261b9666bfc52bf60f256cb1e9d413` | revise |

Compared both with RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and checked the separate Catenae pin `d98523026da5c09570cbcccb02450ed704ae1dd9` locally. Both findings are open and unassigned. No disposition, resolution or independent re-review yet.

## F08-CAT-01 · High · Ignored local files enter the clean publication record

R7, F08, V17, Volume I publishing proof. In two disposable checkouts I placed synthetic `local-only.so` and `local-only.txt` under `book/volume-1/src` before running `python tools/proof.py`. The first used a local Git exclusion. The second put both files in the already ignored `__pycache__` subdirectory. Both generated records identified the checkout as clean and included both files in HTML outputs, absent from tracked inputs. No real restricted material was used.

At `tools/proof.py:138–165`, mdBook sees files outside the Git inventory and the build records every resulting file. At `tools/rehearse.py:12–26`, a matching build record permits these extras. The controls at `tools/test_gate.py:29–49` plant files only after the record exists. An independent digest preserves the mistake if the source directory was contaminated before generation.

Build from isolated reviewed inputs and reject unexpected publication paths against an independent inventory. Close when the clean example passes and the same synthetic files planted before generation are excluded or stop the build, with post-build additions still rejected.

## F01-CAT-01 · Medium · Chunk probe violates the pinned stage contract

R3, F01, V08/V13, II.04 and II.18–19. At `tests/f01/native.cpp:153–175`, the custom stage makes sample values depend on internal run length. Identical seven-frame unit inputs start at 4 for calls [7] and 2 for [2,5]. Both exceed the stated sample range in `tests/f01/README.md:37`. Line 50 labels the stage test-only but omits the conflicting contract. See pinned `requirements/stage.sdoc:157–161`, `requirements/chain.sdoc:50–58,131–139` and `guide/src/writing_a_stage.md:175–180`. Custom stages must preserve output bits across splits. The probe reveals scheduling but cannot establish a supported call-dependent audio mapping.

Pass audio unchanged and observe piece sizes separately. Document split invariance and keep the proposed fixed-block model separate. Close when both schedules produce identical in-range audio matching default chunking, while observed pieces are [4,3] and [2,4,1] respectively and a wrong schedule fails the instrumentation check.

## Scope and limits

I checked revisions with Git, inspected pinned headers and contracts, and used isolated copies on Debian 13 x86-64 with GCC 14.2.0, Python 3.12.14, Rust 1.88.0 and mdBook 0.4.52. I launched `bash -n tests/f01/run.sh` followed by the documented native replay, and the F08 proof and rehearsal commands. Session exits were unavailable after interruption. The F08 records survived. I claim no independent native pass or observed rehearsal exit.

The source supports channel splitting, per-channel planar state, FIFO priming, retained FFT spectrum and the tested oversampling compensation. The fixed-block form remains model-only. Local inspection assumes the stated owner authorization. F02 foreign ownership, hosted native use and distribution remain separate gates.
