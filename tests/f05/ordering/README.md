# F05 · What must a successful handoff make visible?

Phase 0 author experiment for R8, II.10, III.20 and IV.26–28.
[ADR 0007](../../../docs/decisions/README.md) is pending.
This addresses one [V10](../../../docs/VERIFICATION.md#check-matrix) question
from the [handoff review](../../../docs/audits/followup/handoff.md).

## Prediction and model

[The test](tests/handoff.rs) starts with A active and one free reply slot.
The sole worker prepares B. The sole boundary thread finishes a tick of A
and can install B if it sees an offer. Assume one stream and a current B.
An [acquire load](https://doc.rust-lang.org/1.88.0/std/sync/atomic/enum.Ordering.html)
that reads a release store must observe the effects preceding that store.
Each row checks a separate effect using a relaxed atomic as a witness.
Even a stale read is defined. No owners or raw pointers enter the model.

| Signal | Writer and reader | Required observation when seen | Weaken one end to Relaxed |
|---|---|---|---|
| Offer B | Worker → boundary | B is prepared | `relaxed_publish`, `relaxed_take` |
| Reply returning A | Boundary → worker | A's final tick is 1 | `relaxed_retire`, `relaxed_collect` |
| Reply capacity restored | Worker → boundary | Cleanup of A has completed | `relaxed_restore`, `relaxed_reserve` |

In [threaded.rs](../threaded.rs), `Worker::offer` and `Boundary::tick`
exchange an owner through a capacity-one standard channel. Another channel
moves the reply and retired owner together to `Worker::collect`.
The first two signals above are one-shot flags standing in for successful
delivery. Their ordering is a hypothesis about the necessary visibility.
Loom never runs the channel implementation. The actual `desired` check
arbitrates supersession and carries no owner.

The third signal follows the actual `occupied` protocol. Only the boundary
reserves the slot, storing true with Relaxed before sending its reply.
Its next check cannot read the initial false past its own true store.
The worker restores false after collection and cleanup. A relaxed witness
records that cleanup for the test, even though the real boundary does
not inspect disposed state. The controls test this visibility contract.
They do not establish the weakest order sufficient for capacity alone.

Each side polls once per delivery, so a miss ends that attempt. The worker
checks the last tick before joining. The boundary checks cleanup before
exiting. Only the post-join tally uses a standard mutex, outside the modeled
exchange. Coverage assertions require at least one missed offer, outstanding
reply, collection without observed credit and complete round trip.

## Replay

Bash from repository root with Rust 1.88.0, Clippy, rustfmt and a host
C toolchain. The nested [manifest](Cargo.toml) and [lock](Cargo.lock)
isolate the Rust 2024 test from the gain workspace. Online setup only
fetches locked crates.io inputs for this target.

```bash
set -euo pipefail
cd tests/f05/ordering
target=x86_64-unknown-linux-gnu
cargo fetch --locked --target "$target"
```

Continue in the same shell with no `LOOM_*` overrides. Default
[Loom 0.7.2](https://docs.rs/loom/0.7.2/loom/model/struct.Builder.html)
exploration uses no random seed. There is no limit on preemptions,
elapsed time or permutations.
The default branch limit is 1,000 per permutation. The direct test
dependency uses default features and declares
[MIT](https://docs.rs/crate/loom/0.7.2/source/LICENSE). The tree command
reports resolved features and license declarations for build and test
dependencies. No source or binaries are vendored.

```bash
export CARGO_BUILD_JOBS=1
rustc -vV
cargo -V
rustfmt --version
clippy-driver -V
flags=(--locked --offline --target "$target")
cargo tree "${flags[@]}" -e features --format "{p} {l}"
cargo fmt --all -- --check
cargo check "${flags[@]}" --all-targets
cargo clippy "${flags[@]}" --all-targets -- -D warnings
cargo test "${flags[@]}" -- --nocapture --test-threads=1
cargo test "${flags[@]}" --config 'profile.test.package.f05-ordering.opt-level=3' -- --nocapture --test-threads=1
cargo test "${flags[@]}" --release -- --nocapture --test-threads=1
sha256sum ../../../rust-toolchain.toml Cargo.toml Cargo.lock tests/handoff.rs ../threaded.rs
sha256sum target/"$target"/{debug,release}/deps/handoff-????????????????
(cd ../../.. && bash tools/check-rust.sh && git diff --check)
```

## Author results

Source `8b3501eaaf3a2a526b118700d171509858d481f1` on base
`439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c`. Linux 6.18.64 x86_64,
Bash 5.2.37, rustc 1.88.0 (6b00bc388, LLVM 20.1.5), Cargo 1.88.0,
rustfmt 1.8.0-stable, Clippy 0.1.88, Debian cc 14.2.0 and GNU ld 2.44.
Initial `cargo fetch --target "$target"` resolved the lock. Locked offline
fetch succeeded. The target tree included 24 external packages declaring
MIT or dual MIT and Apache-2.0 terms.

Formatting, all-target checks and Clippy passed, as did the gain workspace
script. Repeating the [standalone loop](../THREADS.md#offline-replay) from
the repository root passed 12 sequential and five threaded tests in both
builds. The four executables matched the recorded [sequential](../README.md#offline-replay)
and [threaded](../THREADS.md#author-results) digests.

The test profile ran with its defaults and again with optimization level 3
for the model alone. A third run used the full release profile. All three
passed seven tests with none ignored and gave identical observations.
Of 30 baseline executions, 22 installed B, 12 collected A and two observed restored credit.
That leaves eight missed offers, ten unread replies and ten collections
without observed credit. Each of the six weakened variants triggered its
designated assertion. Both publication variants read unprepared B, both
retirement variants read tick zero and both capacity variants read an
unset cleanup marker. The harness requires the matching panic message
for each control and fails on unexpected success.

SHA-256 at the author build path follows. Local binary hashes can vary
with paths.

```text
6a3177dca3783745b00765ea571974808dad2644947fc0a8df5927048edf13a5  ../../../rust-toolchain.toml
e0da74c4840a3604531c2e8cd55da2a29e403d5751663f55298c99ae5885043e  Cargo.toml
fd37f76bdae06c8954e6ac60a883e626ec180511515e818f7e313d7bbc772baf  Cargo.lock
2409d5175a0be9de19a111e67121567d79407ebeb2d8839235a9b53940799fde  tests/handoff.rs
4e4035d5cbadecf614a3eaf715b10e573e4b30bef3643fdeee61fc0e6338eb1b  ../threaded.rs
67edeaaad4893baab8a98bf8b58ecff4f132ac8d52c645fd3ade72e88480a13f  debug/deps/handoff-350d45c9e9fe95e5
0d5a5c46fc7b60f198d816cd8327a87415613ba3e733928a7631d432f88bd807  debug/deps/handoff-f8b48c64209632e4
41b1ed5939ec8e24e5f0940750dd255bff227950427520d52f501dfba5326969  release/deps/handoff-d3ce9b12dfda905b
```

## Limits

Keep F05 open. [Loom's limitations](https://docs.rs/crate/loom/0.7.2/source/README.md)
include missing load-buffering executions. Counts describe explored runs on
this pin, without probabilities or a proof for all hardware. The model covers
one swap and a credit check. It omits cancellation, shutdown, repeated slot
reuse and actual destruction. See the separate [threaded traces](../THREADS.md)
for synthetic ownership tests. See the [separate model
review](../../../docs/audits/experiments/ordering.md).

V09/V10 still require independent review and actual owner evidence. Miri
was unavailable on the pin (`rustup which cargo-miri`). No native sanitizer
or real-time checks ran. This fixture supports no claims about native handle
transfer, unloading, devices or live processing. V05–08 and V11–17 remain
outside this ordering test, including publication and distribution review.
