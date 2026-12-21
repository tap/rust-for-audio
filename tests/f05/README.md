# F05 · Can a bounded handoff preserve ownership through shutdown?

Phase 0 synthetic experiment for R8, II.10, III.20 and IV.26–30.
[Hypothesis](../../docs/FEASIBILITY.md#f05--publication-and-retirement) for
[pending ADR 0007](../../docs/decisions/README.md) — if we charge each owner
before dispatch, reserve both return slots at installation and quiesce before
draining, the model can reject stale work, preserve the active continuation
and release each owner once, even if callbacks stop.

## Model and observations

[model.rs](model.rs) runs one scheduler action at a time in safe Rust.
The control side can have multiple jobs building but publishes through one slot.
A revision is unique within a stream epoch and has at most one owner.
A newer request supersedes unfinished work even if the new request fails.
Each boundary checks epoch and request again and attempts at most one install.
A full reply or retirement slot defers the attempt. A two-frame fade commits
on its first mixed frame, holds both owners and reserves both slots until
the second frame. Later requests wait for that transition.

[traces.rs](traces.rs) uses a single mono node, one frame per call, a two-frame
delay initialized to silence and output gain in [0, 1]. No physical rate is
assumed. The two samples are the entire mutable history. Each stimulus and
expected sample below is exact in binary32. The tests check both the
predictions and the independent observations of owner identity and destruction.

| Control | Expected and observed in both builds |
|---|---|
| V08/V10 reset | Probe with 0.5 and −0.25, reset, publish and feed three zeros. Output matched the untouched owner at [0, 0, 0]. Deliberately skipping reset failed that comparison with [0.5, −0.25, 0]. |
| Compatible migration | After 0.25, migration at unity gain and inputs [−0.5, 0, 0.125] gave [0, 0.25, −0.5], matching uninterrupted processing. A gain mismatch rejected migration and preserved the 0.125 continuation. All other compatibility dimensions are fixed. |
| Recovery | Invalid gain and failed preparation left cold output absent or kept A's 0.25 continuation. Late B success and failure preserved C's quarter-gain output of 0.125 and C's status. Superseded and cancelled offers returned stale. |
| Backpressure | An unread reply and an uncollected retirement each deferred C through 33 calls. B continued at half gain. Draining the stalled slot allowed C on the next call. A busy publication slot kept the newer job on the worker. |
| Fade | Half old and half new produced 0.125. No early return or cleanup occurred. The second frame used only B, acknowledged B and returned A. The next request waited. |
| Retention | Empty queues with three retained owners and one active owner used 4 of 4 owners and 80 of 100 modeled bytes. Sixteen further requests were rejected. During a pending fade at 40 bytes, both 61 and `usize::MAX` additional bytes were rejected. At 4 owners and 100 bytes, stop drained the fade, pending offer and unfinished job without another call. |
| Quiescence | Closing entry while one call was in flight deferred cleanup. After its exit, restart drained old work, changed epoch and rejected the late completion. Epoch exhaustion left entry closed. |

The six-action test starts with A active and B building. It enumerates all
46,656 length-six sequences over finish B, request C once, finish C, process,
consume reply and collect retirement. Inapplicable actions are no-ops.
For every step it checks the identity of any changed active owner and the
outstanding count and bytes against admissions minus logged releases.
Every sequence ends in stop. There is no random seed.

The worker checks the actual Rust [drop order](https://doc.rust-lang.org/reference/destructors.html)
of five tokens per owner — state, workspace, finalizer, binding, then code.
Every callback checks that the log did not grow. Every completed stop compares
all destroyed identities against admissions and checks zero outstanding usage.
Byte charges are synthetic input costs, excluding test instrumentation.
In the retention trial the worker holds returned owners until teardown.

## Offline replay

Bash from the repository root at source `07f82604dbd3a4357a03e83ec32f46e16b66a18e`
on base `a5e848755f33fce17c04c23a710ebb4fd911a86e`. Install the root
toolchain with rustfmt and Clippy beforehand. The experiment is a standalone
Rust 2024 test crate with only the standard library, no Cargo features or
additional lockfile. The final command checks the separate gain workspace.
The workspace and its CI do not discover these tests.

```bash
set -euo pipefail
out=$(mktemp -d)
echo "$out"
rustc -vV
rustfmt --version
clippy-driver -V
cargo -V
sha256sum rust-toolchain.toml Cargo.lock tests/f05/*.rs
rustfmt --edition 2024 --check tests/f05/model.rs
flags=(--edition 2024 --test -D warnings tests/f05/model.rs)
clippy-driver "${flags[@]}" --emit metadata -o "$out/check.rmeta"
rustc "${flags[@]}" -o "$out/debug"
"$out/debug" --test-threads=1
rustc "${flags[@]}" -O -o "$out/optimized"
"$out/optimized" --test-threads=1
sha256sum "$out/debug" "$out/optimized"
CARGO_TARGET_DIR="$out/target" bash tools/check-rust.sh
```

Author run on x86_64-unknown-linux-gnu, Linux 6.18.64, Bash 5.2.37,
rustc 1.88.0 (6b00bc388, LLVM 20.1.5), rustfmt 1.8.0-stable, Clippy 0.1.88,
Cargo 1.88.0, Debian cc 14.2.0 and GNU ld 2.44. V01–04 checks passed,
including the separate workspace script. Both standalone runs reported
11 passed, 0 failed, 0 ignored. Observed SHA-256 digests follow. Local
executables are disposable and their digests can depend on build paths.

```text
6a3177dca3783745b00765ea571974808dad2644947fc0a8df5927048edf13a5  rust-toolchain.toml
779a0611404d80a00f679f4c5126d466e10d0c9a797233173d388e5029c78711  Cargo.lock
a07adbaa16c5856831dd3e07ce54d98998ce229695893e6efe19a3abdfd593b0  tests/f05/model.rs
edc5f29421beeeb0e854c1b23fb39f100d1bc2324e3cd8fab17057a5ccc272d2  tests/f05/traces.rs
bede5d1bf7aefd2d3ec7ffea5dc2562ec033d43944ed2e77a7285b1f04997533  $out/debug
5b25ff1b89f7f1db57ff452a328f9fb49b021c56543843157c1e942289d7799c  $out/optimized
```

## Decision limits

Keep F05 open. The bounded traces support prototyping the reservation rule
and controlled stop/restart. They grant no live transfer, migration or unload
approval. The scheduler assumes indivisible actions, closed entry prevents
re-entry by construction, and taking back jobs models a completed join.
The log uses single-threaded test instrumentation. Tokens stand in for
resources, and preparation failure occurs after all tokens exist.

V09 and V10 still need independent safety review, actual owner and thread
traces, partial construction, shutdown races and memory ordering checks
including release/acquire in both directions. No concurrent primitives were
exercised with Loom. `rustup which cargo-miri` found no Miri on the pin.
There was no foreign code to sanitize. V11–15 require separate measurements
or real backends, including F06 timing, allocation/free checks, actual F02
ownership and F03 pointer-bearing migration rejection. Keep unproven owners
confined and withhold unloading. V05–07 and V16–17 publication, diagnostics,
graph and distribution work are outside this fixture. No Catenae inputs,
external dependencies, assets or distribution are involved.
