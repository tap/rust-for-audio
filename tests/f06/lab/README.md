# F06 · Measure the callback workload with silent output

**Exploratory pacing only. Live admission stays closed.** The
[manual workflow](../../../.github/workflows/audio-lab.yml) can rehearse
on a hosted runner. Physical trials require separate private infrastructure.
This harness has no microphone path, Catenae or generated code.

## What runs

The [build script](build.rs) extracts the constants, state and callback
directly from the [fixed Rust screen](../budget.rs). The
[driver](observe.py) checks the source digest before building.
The lab crate has its own lock and workspace. The optional device build
uses [CPAL 0.16.0](https://docs.rs/cpal/0.16.0/cpal/) under Apache-2.0.
Review its transitive packages and platform SDK terms before deployment.

[The stream](src/main.rs) requests mono binary32 at 48 kHz and a fixed
64-frame callback. Select exactly one output by its full configured name.
The host API may convert audio, change a device setting or deliver a
different number of frames. Verify the actual physical route, clock,
rate and period independently. Never substitute the default device on
failure. A successful device-name match alone cannot exclude virtual
devices. Keep the interface physically isolated from listeners. On
macOS the stream can start during construction and change the buffer
size. Check and restore device settings after the trial.

Each delivery is silenced, including on failure and after the recording
window. An unexpected length or stream error latches a failure. The
fixed graph runs in scratch storage with the original four-path schedule.
Each slice exposes eight events and one look-ahead head. The measured
window covers silencing, setup, processing and most row writes. It ends
before validation and count publication. This excludes wrapper and driver
work. Preallocated storage and atomic publication do not establish
real-time safety. Backend error handling, unusually large deliveries
and teardown costs are unqualified.

## Rehearse on Linux without a device

In Bash at the repository root, use Python 3.12 and the repository
toolchain. Fetch packages online once even for the feature-off build
so Cargo has the registry metadata. Subsequent builds use offline mode.

```bash
manifest=tests/f06/lab/Cargo.toml
cargo +1.88.0 fetch --locked --target x86_64-unknown-linux-gnu --manifest-path "$manifest"
cargo +1.88.0 test --locked --offline --manifest-path "$manifest"
python3 tests/f06/lab/test_observe.py -v
python3 tests/f06/test_validate.py -v
python3 tests/f06/lab/observe.py rehearse
```

The default manual dispatch runs this rehearsal on Ubuntu 24.04.
It uses a temporary directory and discards the synthetic rows. Success
means the data path worked, even when the timing screen prints a
rejection. It can never create accepted hardware evidence.

## Private lab dispatch

Do not register hardware runners with this public repository. Before
any physical run, meet the [device preparation and review criteria](../DEVICE.md)
including independent safety review, detector checks and isolated output.
The workflow is a proposal for a private organization mirror.

1. Mirror only reviewed revisions to protected `main`. Prevent untrusted
   contributions, PR workflows and alternate workflow refs from targeting
   the lab. Restrict the [runner group](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access)
   named `audio-lab` externally to this private repo and this exact
   workflow on `refs/heads/main`. Require reviewers and a main-only
   deployment rule on the `audio-lab` environment. Leave capture disabled
   if these controls are unavailable. Labels alone cannot enforce trust.
2. Use dedicated, clean native macOS and Windows hosts with the respective
   default OS labels. No WSL. Reserve the interface exclusively. Provide
   Git, a working platform linker and SDK, Python 3.12 as `python`,
   rustup with Rust 1.88.0 and a trusted matching dependency cache.
   Prepare the locked dependencies above for each actual target. Disable
   unreviewed Cargo config and tool overrides. Keep runner credentials
   separate from the evidence directory.
3. Set `F06_DEVICE` and `F06_EVIDENCE_ROOT` on each runner. Use an existing
   absolute directory outside the checkout with private permissions or
   Windows ACLs. Set repository variable `F06_APPROVED_SHA` to the reviewed
   full main commit. Dispatch the workflow from that commit with the
   desired OS. Confirm the exact revision and lab availability at the
   environment approval. Clear the variable when finished.
4. The job checks the OS, revision and selection before invoking capture.
   It sets the explicit arming value for this step only. No job uploads
   traces. Keep every attempt locally including partial files and failure
   status. Examine the physical host after timeout or interrupted teardown.

## Interpret the results

Calibration takes 1,000 empty clock pairs in a separate process. Reject
zero or above-budget readings even on coarse clocks. Each capture gets
a fresh directory with calibration, an attempt manifest and raw CSV.
Expect 20,000 consecutive rows with 10,000 completed fades. The
controller latches a missed 60-second polling deadline before teardown.
The supervisor imposes a separate 90-second process timeout. No automatic
retry. A successful parse produces a summary with unknown underrun and
allocation counters. A physical observation above 666,666 ns returns 2.
Any nonzero exit rejects the attempt.

### Check the spacing between callbacks

Fast work can still arrive in bursts. The last CSV column,
`entry_interval_ns`, measures the time between successive entries into
`Engine::tick` using the existing host clock readings. The first row
uses zero because it has no predecessor. Each subsequent interval must
be positive and at least as long as the preceding measured work on this
serial stream. The parser rejects older six-column traces. Keep their
original reader with them. The interval calculation and one additional
atomic store are inside the new work timing window.

In `summary.json`, `entry_intervals` reports 19,999 intervals, their
minimum, maximum and sum from the first entry to the last. At the
requested 64 frames and 48 kHz, uniform delivery would span about
26.6653 s. Two descriptive counts flag intervals strictly shorter than
half a period or longer than two periods. These comparisons use the
unrounded period. Inspect the corresponding raw rows against independent
driver and scheduling logs. Host entry times cannot establish the
physical sample clock, prove a discontinuity or count underruns.
Rehearsal runs as fast as possible. The counts do not affect exit status.

Do not use these records as [V12 reports](../validate.py). This is a
smaller pacing record. It lacks independent profile verification, full
callback timing, discontinuity detection, allocation/free accounting,
external plan custody and authenticated provenance. The [former
rejection](../PAIRED.md) still stands.

## Local verification

2026-12-21 UTC, `166b671e94c99fb89c6d2de00929a02dd841eaa6`, Linux
6.18.64 x86-64, Debian 13.7, CPython 3.12.14, rustc and Cargo 1.88.0.
Both the default and `--features device` builds passed the following
checks from `tests/f06/lab`. Run formatting once. Repeat Clippy, test and
build with the feature flag before any `--` argument separator.
The feature build linked Debian libasound2t64 1.2.14 through a local
pkg-config file pointing at the installed library. On a provisioned
Debian host use pkg-config and the corresponding development package.

```bash
cargo fmt --all -- --check
cargo clippy --all-targets --offline --locked -- -D warnings
cargo test --locked --offline
cargo build --release --locked --offline
```

All three Rust tests per configuration and four Python lab tests passed.
Without arming, the release device binary rejected capture with zero
calls. A clean-cache rehearsal completed 20,000 rows and reported a
timing rejection. No physical device, private mirror, Actions dispatch,
macOS or Windows build was exercised. No hardware qualification or
distribution permissions follow.

### Interval replay on Linux

2026-12-23 UTC, `a43b43be02747e8af60beaec9df4f08d6af6ca19` based on
`9260f699388d45d1e11ebb7f939d379a2d1b93a5`. Linux 6.18.64 x86-64,
CPython 3.12.14, Rust and Cargo 1.88.0, Clippy 0.1.88, rustfmt 1.8.0.
From `tests/f06/lab` with the locked dependency cache and local ALSA
link setup described above, use a fresh temporary Cargo target directory
per configuration.

```bash
export CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
cargo fmt --all -- --check
cargo clippy --all-targets --locked --offline -- -D warnings
cargo test --locked --offline
cargo clippy --all-targets --locked --offline --features device -- -D warnings
cargo test --locked --offline --features device
python3 -B test_observe.py -v
python3 -B ../test_validate.py -v
python3 -B observe.py rehearse
env -u F06_ARM -u F06_DEVICE -u F06_EVIDENCE_ROOT python3 -B observe.py capture
```

Formatting, lint, three Rust tests per configuration and both sets of
seven Python tests passed. The release rehearsal processed 20,000 rows.
The final disarmed command exited 1 as expected. No sound device was
exposed. No device stream, physical trial or platform qualification.

The synthetic pause test preserves all work durations and the exact
26,665,333,333 ns span. It detects one 3,333,335 ns interval followed
by three of 666,666 ns. In separate disposable copies, comparing against
the current work duration, rounding the half-period before comparison
or replacing the maximum with 1,333,334 ns each failed its targeted
test. Independent review and device evidence remain open.
