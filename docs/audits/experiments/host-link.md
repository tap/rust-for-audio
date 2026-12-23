# F03 host link review

2026-12-23 UTC · Independent compiler and verification review · R5, IV.17/20/33, V14/V17

**Ready for owner review as a local link observation.** No new findings in the scoped diff. Keep generated calls disabled. AUD-TGT-01 through 03 remain open under docs/audits/target/REVIEW.md. ADR 0006 remains pending.

Reviewed tests/f03/provenance/link.py at `43102004e1ecdb2928077508a866d38e9e12b640` against `9260f699388d45d1e11ebb7f939d379a2d1b93a5`, then LINK.md and README.md at `277d6d960c3b00b48e51c7d3876a4c7129374d58`. No further code changes at the documentation pin.

From the repository root on Debian 13.7 amd64, Linux 6.18.64, Bash 5.2.37, CPython 3.12.14, GCC 14.2.0-19, binutils 2.44-3, coreutils 9.7 and the local Debian LLVM/Clang 19.1.7 staging tree, ran `git diff --check 9260f69 277d6d9` (clean) and the LINK.md Replay block after local tool setup. Both script digests matched. Statuses were 0, 2, 2, 2, 1, 0. The wrong tree failed for the intended reason. The full replay verified 785 headers, 3,243 macro lines, six prior controls, both changed links and five further evidence controls.

- **link.py lines 72–118.** A separate `python -ISB -` harness repeated the object build and three G++ links with the same flags. GNU `sha256sum` confirmed the object and worker digests in LINK.md. Splitting at `-fresolution=` and the next space recovered the command pin. The empty prefix changed only the extra `-Lstartup` argument after normalization. Its trace stayed identical. The startup alias changed exactly one trace name and preserved every resolved path. All three output files matched the worker pin.
- **Lines 42–69.** Independently recomputed the raw trace, resolved names and ordered file digest pins using `os.path.realpath` and `sha256sum`. Counted 27 rows, 19 distinct resolved paths and five startup or termination objects. In memory, the checker accepted a different valid temporary basename. It rejected a different directory, extra suffix, short basename, missing leading space or final LF, changed object spelling, added search path, missing command and duplicate command. It also rejected removing the trace’s last LF, swapping the first two rows, respelling the object, removing repeats, appending an unavailable name and changing the staging prefix.

The command check covers the selected collect2 line. It does not authenticate other diagnostics or prove actual tool selection. Trace comparisons occur after linking on trusted, stationary inputs. No independent source authentication, installed package, runtime resolution, permissions, lifetime or rights review. No worker loading, launch, JIT, Rust, audio, hardware or release testing. No private logs or binaries retained here.
