# F02 and F05 · Offline stop and restart

Phase 0 author experiment for R3, R7, R8, II.15–17, IV.26–28 and the
confined part of [F05](../../docs/FEASIBILITY.md#f05--publication-and-retirement).
Can a **reset probe owner** start with the same silent tail as an untouched
instance? Can failed preparation or cancellation leave the old stream intact?
This tests reuse after reset, distinct from discarding a disposable probe and
allocating a fresh instance. Keep ADRs 0003 and 0007 pending.

[restart.rs](restart.rs) forbids unsafe code. It uses the existing
[private Rust boundary](owner.rs) and unmodified C++ bridge on one thread.
One slot holds the active owner and one holds a prepared candidate.
A synchronous call returns before any stop. Stop takes and drops the active
owner. The empty slot rejects rendering. Start requires that gap and consumes
the pending owner. Shutdown also cancels any pending work. There is no device
callback or concurrent entry. The executable keeps native code loaded for
its lifetime.

## Predictions and observations

The [F02 contract](README.md) fixes mono 48 kHz, half gain and a two-frame
delay. These binary32 tags are exact. Three silent frames cover both stored
samples and one further frame. Every row passed in both builds.

| Trial | Required and observed |
|---|---|
| Stop and restart | Record [0, 0, 0] from an untouched owner. Leave +¾ and −½ in its history. Probe a different candidate with +½ and −¼, observe two zeros and reset it. Stop the old owner. An attempted render in the gap returns no output without native processing. Start the prepared candidate. Three zeros in give [0, 0, 0], exactly matching the untouched trace. |
| Retained probe | In a separate build, skip the candidate reset. Require exit 101 at restart.rs line 87, column 5 with [¼, −⅛, 0] against [0, 0, 0]. A generic panic cannot pass. |
| Preserve continuation | Prime with [0, ½, −¾] before each replacement. Cancel after preparation, inject construction failure after initialization, then inject reset failure after the probe in separate trials. Each candidate is destroyed before continuing. Each following silent input gives [¼, −⅜, 0] on the same active stream. |
| Shutdown | Leave one active and one pending. Reject a third request as busy without any extra initialization or processing. Shut down directly. Both owners are destroyed before any further render request. A closed render returns no output. Repeated shutdown leaves all counts unchanged. |

The [runner](run.sh) links two additional Rust executables with the same
native archive. Each repeats F02 first. The `f05_restart` build then checks
native counter changes at the transition points. It adds six completed
initializations, six destructions and thirteen processing calls, with no
additional cleanup reports. This includes the initialized object destroyed
inside the failed constructor path. The `retain_history` build must fail on
the first comparison after restart. It does not run the remaining trials.

These are thread-local aggregate counts and single-owner moves, without
per-handle native IDs. Busy checks admission only. No continuation after
Busy, byte budget, migration, transfer, quiescence race, code removal,
device, real-time, JIT or live swap claim. The [F05 ordering and threaded
traces](../f05/README.md) use synthetic owners. F05 and V10 remain open.

## Local replay

Use the [authorized private setup](README.md#replay) and the same pin, input
archive, versions, rights, arithmetic and [sanitizer scope](README.md#follow-up--v09-native-sanitizers).
Run from the project root in Bash on Debian 13 x86-64. Rust 1.88.0 with
Clippy 0.1.88 and rustfmt 1.8.0-stable. No Cargo dependency changes.
The original source baseline was `23ce4bbd460be935bff927cdb05e720aa3b0abfd`.

```bash
set -euo pipefail
umask 077
out=$(mktemp -d)
bash -n tests/f02/run.sh
rustfmt +1.88.0 --edition 2024 --check tests/f02/owner.rs
lint=(clippy-driver +1.88.0 --edition=2024 -Dwarnings --cfg f05_restart --emit metadata)
"${lint[@]}" -o "$out/restart.rmeta" tests/f02/owner.rs
"${lint[@]}" --cfg retain_history -o "$out/retained.rmeta" tests/f02/owner.rs
bash tests/f02/run.sh ../catenae-f01
bash tests/f02/run.sh --sanitize ../catenae-f01
```

Keep all outputs private, including the disposable metadata under `$out`.
2026-12-21 UTC. V01–04 checks above passed. An initial Clippy attempt
targeting /dev/null could not write metadata. Both checks passed using private
files. Sanitized execution required an authorized local environment outside
the sandbox for leak detection. GCC 14.2.0 instrumented the C++ units only.
The unchanged thread-trait, missing-link, gain and unrelated-panic controls
passed. Both modes rejected `CI=true` with exit 2 and the wrong clone `.` with
exit 1. V08/V09/V13 evidence covers the traces above. Other targets, Miri for
foreign code, timing, publication and distribution remain outside this test.

**AUD-F05-RESTART-01.** The initial runner with SHA-256
`ea054fc3c7491e2aa657c35f11ac98aa535141586449368b809edee6ff6b9179`
checked the success marker only under sanitizers. The revision checks both
modes. In a private copy beside the same three source files, replace
`run_checked restarted` with `run_checked caller` and run the ordinary command
with Bash tracing kept private. The original caller returned zero. The runner
exited 1 at the missing restart marker, as required.

SHA-256 for changed sources and additional temporary executables follow.
The earlier F02 executable and archive hashes still matched.

| File | SHA-256 |
|---|---|
| run.sh | `c23890d4fdc7d269936328027aecc8331a063309504d95f8fd42cc84fb74b0d4` |
| owner.rs | `4b2a6a9293490f1f5c68c8f6df31578a7883ba0d8239da6843ceebaa41401848` |
| restart.rs | `fff615ef1991c1fe771f2b3345f748c1b6e06d5d9300c74e0b678649bf53a409` |
| normal restarted | `478fe25cec84ffec32e87ce678ec60681daedcf5db889fecebbc6cf340aaff3d` |
| normal retained | `fb134343ea86fb58afd4b1a193017c5a772043006b4aab0b5d5557c5f3943d15` |
| sanitized restarted | `8d9460e368181f746ab0e82c2c248b1c94ea8bd3a5606bfa7c9eed4a81e8ba86` |
| sanitized retained | `396fc38ceef3aac23b1fae05ebf7085f36c7e70676c2ac58a6bba8ed2a0e1748` |
