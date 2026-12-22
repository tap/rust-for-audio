# Volume I · trial preparation review

2026-12-22 UTC · [book cf40c1d](https://github.com/tap/rust-for-audio/commit/cf40c1d4e953cd30a334ce5771eb33f8dc4e7cab)
· [packet instructions](../../../trials/volume-1/README.md)

**Ready for a human trial.** An independent reviewer checked the reader
path, exercise evidence and evaluation criteria at
`ca3c978b030d458bf94e338d3f780b1801c76688`. Both findings below were
fixed and independently rechecked at
`114730b67a47751eb49a7e7ae9d699ab4c6ff171`.

- **AUD-TRIAL-RESUME-01 · Medium · R1 · addressed.** The
  [resume instructions](../../../trials/volume-1/START-HERE.md#keep-your-work-between-sessions)
  checked for a lockfile immediately after I.01. The printed listing
  command exited 2 in a fresh Rust 1.88.0 project. The lockfile is
  first generated during I.02. Separate Bash sessions now resume
  before and after that command.
- **AUD-TRIAL-Z-02 · Medium · R2 · addressed.** The
  [rubric](../../../trials/volume-1/FACILITATOR.md#evidence-by-lesson)
  required the first different PCM frame. Task Z asks for the onset
  and whether the two indices must agree. The checker does not print
  the second index. The revised criterion tests the requested reasoning
  and reserves the measured index for the debrief.

The reviewer also checked the I.12 use of a returned frame after the
cue expires and the explicit I.17 diagnosis of a consumed source.
The two records and rubric match all 27 entries including Y and Z.

## Rehearsal scope

On x86-64 Linux with Bash, Rust 1.88.0 and Python 3.12.14, a fresh
extraction passed `bash tools/pilot-preflight.sh` from `lessons/`.
The I.01 creation and I.02 check, build, run and test steps passed
with a new shell at both breaks. The greeting and zero tests matched.
The I.07 writer compiled and the I.09 C++ probe ran. The packet
path included spaces and a non-ASCII character. All 78 extracted Bash
blocks passed `bash -n`, and all 34 distinct paths referenced through
the packet variable resolved. Independent checks exercised the sample
edit and the earlier and final WAV checkers without the answer tree.

The [main CI run](https://github.com/tap/rust-for-audio/actions/runs/51128010506)
used the full checkout for the continuous automated replay and
35-page PDF. The packet checks cover setup and selected transitions.
No human results, cross-platform replay, release or pacing acceptance.
