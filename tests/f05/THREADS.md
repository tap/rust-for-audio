# F05 · Two-thread ownership experiment

Phase 0 author evidence for R8, II.09–10, III.20 and IV.26–28, V10.
[ADR 0007](../../docs/decisions/README.md) remains pending.
[threaded.rs](threaded.rs) isolates a narrower question than the
[sequential model](README.md). Can a stalled return path preserve unique
ownership through cancellation and shutdown on two real threads?

## Protocol and predictions

The test thread is the sole worker. It charges each synthetic owner before
publication and releases the charge after destruction. The second thread
simulates boundaries. Each tick advances a private counter as a witness of
continued use. There is one stream, a fresh nonzero revision per request
and no audio. Both [channels](https://doc.rust-lang.org/1.88.0/std/sync/mpsc/fn.sync_channel.html)
have capacity one. A single reply carries any returning owner with it.

Only the boundary thread reserves the reply slot. A worker release-store
restores credit after draining the reply and disposing of any returned owner.
The boundary checks credit with an acquire-load before taking an offer.
It checks the desired revision at installation. A cancellation observed
there returns the candidate unused. A later cancellation leaves a committed
installation in place. The channels move the owners. The
[atomics](https://doc.rust-lang.org/1.88.0/std/sync/atomic/enum.Ordering.html)
carry control state.

| Test | Required observation |
|---|---|
| Supersession and cancellation | A busy publication returns C to the worker. B superseded by C and C cancelled before its tick both return at zero ticks. A advances through ticks 1–3 and retires on D's installation. |
| Rejected request | With A active and B pending, C exceeds the byte or count cap independently. Both rejections supersede B. A advances to tick 2 and B returns stale with zero ticks. |
| Full return | With A's reply unread, 32 more ticks keep A active. Draining permits B on the next tick. At 80 charged bytes, 21 and `usize::MAX` fail. At three owners and 100 bytes another owner fails. Stop drains active B, retired A and a queued candidate without another tick. |
| Entered call | Pause with A live, queue another offer and request stop. The simulated call makes a final access to A after the stop signal. [Join](https://doc.rust-lang.org/1.88.0/std/thread/struct.JoinHandle.html#method.join) returns active state and the offer receiver to the worker before shutdown cleanup. |
| Stress | In each of 16 runs, race cancellation against 256 offers, each followed by a required successful replacement. Either race result is legal. Stale owners have zero ticks and each replacement returns the previous active identity with positive use, if present. Race a final offer against stop. |

Each shutdown checks zero charged count and bytes and compares all five
destructor records per admitted identity against worker thread ID and
expected order, ending with the synthetic code token. Scheduling varies
without a seed. The test does not require both race outcomes in a run.

## Offline replay

Bash from repository root, source `0105fd68a158e73f1b6435da66e8b468b6d0cd40`
on base `22b68269947badedc4172296d6c81e80f58a5612`. Use the root Rust pin
with rustfmt and Clippy installed. These standalone Rust 2024 test crates
use the standard library alone, with no new lockfile, features or external
dependencies. The gain workspace check is separate.

```bash
set -euo pipefail
out=$(mktemp -d)
echo "$out"
uname -srmo
bash --version
cc --version
ld --version
rustc -vV
rustfmt --version
clippy-driver -V
cargo -V
sha256sum rust-toolchain.toml Cargo.lock tests/f05/*.rs
for crate in model threaded; do
    rustfmt --edition 2024 --check "tests/f05/$crate.rs"
    flags=(--edition 2024 --test -D warnings "tests/f05/$crate.rs")
    clippy-driver "${flags[@]}" --emit metadata -o "$out/$crate.rmeta"
    rustc "${flags[@]}" -o "$out/$crate-debug"
    "$out/$crate-debug" --test-threads=1
    rustc "${flags[@]}" -O -o "$out/$crate-optimized"
    "$out/$crate-optimized" --test-threads=1
    sha256sum "$out/$crate-debug" "$out/$crate-optimized"
done
CARGO_TARGET_DIR="$out/target" bash tools/check-rust.sh
git diff --check 22b6826
```

## Author results

Linux 6.18.64 x86_64-unknown-linux-gnu, Bash 5.2.37, rustc 1.88.0
(6b00bc388, LLVM 20.1.5), rustfmt 1.8.0-stable, Clippy 0.1.88,
Cargo 1.88.0, Debian cc 14.2.0 and GNU ld 2.44.

At `b0b70ef3d4c6f42e4b5fbcd7ecec510ea3ffa93a` the full replay passed
V01–04, including the separate gain workspace. Both builds passed 12
sequential tests and the initial four threaded tests. After the rejection
regression was added, the threaded formatting, lint, build, tests and
digests above were repeated with `crate=threaded` and a fresh output
directory. All five threaded tests passed in each build, none ignored.
The unchanged sequential inputs, pins and binary hashes matched the
[original report](README.md#offline-replay). SHA-256 for the final threaded
run follows. Local binary digests can depend on build paths.

```text
4e4035d5cbadecf614a3eaf715b10e573e4b30bef3643fdeee61fc0e6338eb1b  tests/f05/threaded.rs
47c943e8f13b118404c8287fd06b9b92aeb8bdf0fad8512903d97e9d69d6a5ad  $out/threaded-debug
d2f6b6013cf8e9c4bbdc1a8f1e4ba0363f30cefb870f1cfe4ae44ee292219f61  $out/threaded-optimized
```

**AUD-F05-thread-01 · low, awaiting recheck.** The original shutdown trace
drained the pending candidate without observing whether a rejected request
had superseded it. The added stepped test checks both limits. This negative
control moved the desired revision update past both checks. The test failed
as predicted with exit 101, observing B's first tick `(2, 1)` instead of A's
second `(1, 2)` in the byte case.

```bash
set -euo pipefail
out=$(mktemp -d)
sed -e '/self.control.desired.store(id, Ordering::Release);/d' \
    -e '/self.usage = (count + 1, used + bytes);/i\        self.control.desired.store(id, Ordering::Release);' \
    tests/f05/threaded.rs > "$out/mutant.rs"
rustc --edition 2024 --test -D warnings "$out/mutant.rs" -o "$out/mutant"
"$out/mutant" --exact rejected_request_still_supersedes_a_pending_offer
```

## Limits

Keep F05 open. The worker and harness wait on channels and join. Stepped
tests use blocking rendezvous outside the tick, and the entered-call test
deliberately waits inside a simulated call. The free-running loop yields.
Instrumentation uses a mutex and growing vectors. The caps cover synthetic
charges alone. No evidence establishes allocation-free, lock-free or
bounded-time channel internals, panic recovery or a real-time callback.
No F06 timing or allocation measurements were taken.

The original independent review covers only the sequential model. V09/V10
still need independent review and ordering analysis. No Loom exploration
or native sanitizer run was performed. There is no foreign code here and
`rustup which cargo-miri` found no Miri on the pin. Restart, fades, probe
reset, migration and failed preparation remain sequential evidence only.
Actual F02 owners, F03 code, executable memory, unloading, real devices
and live transfer remain outside this test. Other verification scopes and
exclusions follow the [sequential report](README.md#decision-limits).
