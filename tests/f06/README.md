# F06 synthetic callback screen

Phase 0 experiment for [F06](../../docs/FEASIBILITY.md#f06--real-time-admission)
and [V11–12](../../docs/VERIFICATION.md#live-qualification). Can a fixed Rust
workload enforce a service cap under continuous demand and detect inadequate
headroom even when the entire period would suffice? Live admission remains
closed regardless of this result.

The [paired timing protocol](PAIRED.md) compares two shared-host loads.
The [dedicated-target follow-up](DEVICE.md) defines a proposed capture
protocol and a separate offline report validator. Hardware evidence is pending.

## Predeclared profile

- No device. Single-threaded, unpaced, in memory. Only mono binary32 at
  48,000 Hz and 64 frames. One period is 1,333,333 ns rounded down. Reserve
  50% headroom. Reject any observation above 666,666 ns, including first use.
- Begin at absolute frame zero, epoch 1, zero delay and unit gain. Alternate
  +0.25 and −0.25 input blocks. Each boundary attempts one 64-frame linear
  crossfade between a unit-delay path at unity and one at half gain.
  Copy one compatible delay sample (4 bytes), run both paths at equal latency,
  and advance the incoming weight from 1/64 to 1. The optimizer may share
  identical work. No extra alignment buffer. One common smoothed master
  gain after the mix moves halfway to target each frame.
- Inspect up to eight prevalidated master automation events, including rejects.
  These are scheduled in advance outside both generations. No live edits
  during fades. Alternate targets 0.25 and 1 at offsets 1, 9, …, 57. Each
  block has at most nine contiguous processing spans. A prebuilt slice with
  an extra event models instantaneous refill after every removal. A future
  head stays queued. Current stale-epoch and late entries are discarded.
  The harness generates all frame positions within the fixed window.
- One peak snapshot overwrites the last with no reader. Model reserved
  retirement and acknowledgement slots as flags. Repeat four boundaries
  with both free, retirement full, both free, reply full. Defer on either
  stall. Require exactly 20,000 invocations, eight applications each and
  10,000 completed fades at the expected positions. A zero timing is invalid.
- Measure 1,000 empty clock pairs separately. No timing subtraction or
  callback warm-up. Time each call including snapshot and optimization
  barriers with `Instant`. Exclude producer work, assertions and reporting.
  Report nearest-rank median, p99, p99.9, maximum and counts above the work
  limit and full period. First use contributes to the distribution.

## Replay

From repository root in Bash on x86_64-unknown-linux-gnu with the repository
Rust 1.88.0 components and GNU binutils, run `bash tests/f06/run.sh`. This
standalone edition 2024 fixture uses only the standard library, no Cargo
packages, features or extra lockfile. The script checks formatting and lint,
links and tests debug and optimized binaries, then launches a fresh optimized
process. Each run prints a fresh directory under `target/f06/` containing
the binaries, callback disassembly and `SHA256SUMS`. The script saves and
hashes `observation.txt` before returning the observer status, including 2
on timing rejection. Verify the manifest with `sha256sum --check` from the
repository root at the same source revision. Shared-host scheduling can
change results between runs. Use `bash tests/f06/run.sh --check` for the
same build and deterministic checks without taking another timing sample.

The tests cover order, half-open boundaries, stale and late credit usage,
stalls and resumed migration, wrong rate or block size, missing samples and
a planted 666,667 ns maximum. A control-side double tries this over-budget
edit and an explicit reference request both cold and with a pending impulse.
It checks the named failure, stopped state or previous continuation and a
small independent offline half-gain delay trace.

## Evidence boundary

Only the fixed workload is exercised. There is no device negotiation,
real queue, producer thread, critical event overflow handling, ownership
transfer, general graph validation, backend identity verification or
interpreter qualification. This is a screen of internally generated data.
The assembly check requires a leaf callback with scalar multiplication,
no visible calls or system calls and only local jumps on the pinned build.
The [separate offline probe](allocation/README.md) counts Rust global
allocator calls in its own build. The timing observer still lacks allocation
and free counters. Lazy initialization and resolution, device underruns,
device clock behavior and floating-point environment remain unverified.
Before live use require independent review, F05, instrumentation
and fresh V11–12 evidence with each actual backend, transition and device.

## Review follow-up

- **AUD-RT06-01**. Check all 64 outputs in both fade directions with exact
  dyadic predictions. For a constant 1/8 signal the downward ramp drops by
  1/1024 per frame and reaches 0.09375 at frame 31. In reverse, automation
  halves the master gain at frame 31 and holds it from frame 32.
  `bash tests/f06/run.sh --check` passed all six tests in debug and optimized
  builds, formatting, lint and the assembly check. In a disposable copy,
  forcing weight 1 after frame 0 failed both direction checks at frame 1.
- **AUD-RT06-02**. Exercised directory creation and report handling in a
  disposable copy with the build replaced by stub observers returning 2
  then 0. Both statuses propagated. Both distinct reports remained intact
  and both manifests passed `sha256sum --check` after the second run.
  No new timing observation was taken.

## First observation — rejected for headroom

Historical source at `5b70a1a2307f6014c0865f8286308a9349c5ba6f`.
The original run used the paths below before per-run directories.

On the shared Debian 13 host (Linux 6.18.64 x86_64, reported Xeon Platinum
8573C, cgroup CPU quota 200000/100000), `bash tests/f06/run.sh` returned 2.
Used rustc 1.88.0 (6b00bc388, LLVM 20.1.5), rustfmt 1.8.0-stable, Clippy
0.1.88 and GNU objdump 2.44. Formatting, lint, all five tests in both builds
and the optimized leaf check passed. The timing screen failed.

| Window | Count | Median ns | p99 ns | p99.9 ns | Max ns | Above limit | Above period |
|---|---:|---:|---:|---:|---:|---:|---:|
| Empty timer | 1,000 | 22 | 24 | 32 | 75 | 0 | 0 |
| All callbacks | 20,000 | 299 | 496 | 28,075 | 2,825,173 | 3 | 3 |
| Completed fades, included above | 10,000 | 335 | 515 | 25,493 | 1,711,742 | 2 | 2 |

First callback 1,123 ns. All blocks had 64 frames. Applied all 160,000
inspected events, with zero late, stale or future and one pending.
Retirement and reply were each full 5,000 times. The last peak was
0.24927042. The cgroup recorded 37 throttled periods across build and
execution combined. No per-callback attribution is available. Keep this
profile excluded. Reassess load and scheduling on a dedicated target before
considering any live path. Use stopped/offline processing in the meantime.

Input and output SHA-256 at this observation, based on
`a5e848755f33fce17c04c23a710ebb4fd911a86e` plus the following fixture.

```text
39e47e3295bdd78a33de42627b5edca6c38de95f32599be83258112750885c4f  tests/f06/budget.rs
99f31467335473ad147cd4003b0bcf87d5ac893f02ead4b8106af4d7119417b5  tests/f06/checks.rs
9573f1dcd1f7b697c806b67dc6b1ae2932b665de1bf1dd621c45745c0f07a111  tests/f06/run.sh
945d588208ea150c1ca2823a6149e131d260a244a827ba81eef1d15bf74ea6be  target/f06/budget
57fcbf5fd132eb83e92b319c6b470735c662a4d484430bc7407c84fe3a70d19f  target/f06/callback.asm
a4ff4d1875545c764363dc038ebdc5abe9e1d35e71d06910c041594dedd7637a  target/f06/observation.txt
```
