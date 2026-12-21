# F06 / V12 · Rust allocator probe

**Offline prototype. Live admission stays closed.** The historical
[headroom rejection](../README.md#first-observation--rejected-for-headroom)
stands. This run measures no time and supplies no device counters.

## Replay and rejection rule

From the repository root run `bash tests/f06/allocation/run.sh`. Use the
repository Rust 1.88.0 toolchain with rustfmt and Clippy on
x86_64-unknown-linux-gnu, Bash and GNU utilities. Standard library only,
edition 2024, no Cargo resolution, features or added dependencies. The
script prints a fresh directory under `target/f06/`. It checks formatting,
lints both variants, runs each as a new process with default rustc flags
and again with `-O` (both with `-D warnings`), then hashes and verifies
inputs, generated sources, binaries and logs in `SHA256SUMS`.

The script copies [budget.rs](../budget.rs) and appends [probe.rs](probe.rs)
to access the private callback. Its original unsafe-code prohibition stays
in force. The separate [entry point](main.rs) never runs the timer. It
uses the [same stimulus](../README.md#predeclared-profile) from reset with
no callback warm-up. Require 20,000 consecutive blocks with eight applied
events each and one pending head at the end. Check the fade direction or
unchanged scale on each block. Require 5,000 visits each to downward fade,
retirement stall, upward fade and reply stall, in order. Report each first
visit. Reject any nonzero count in any invocation with status 2 and its
zero-based index.

The standalone process has one thread and no test runner. Reset four
process-wide counters immediately before each call and collect them after
the output and peak pass through the optimization barrier. Stimulus setup,
checks and printing run outside those windows. Counts represent method
entries, including attempts, with zeroed allocation and reallocation
reported separately. A free cannot cancel an allocation. Concurrent work
would invalidate attribution. The 64-bit counters wrap after 2⁶⁴ calls to
one method in a window.

Before first callback entry, require an allocation alone, its free alone,
a zeroed allocation alone, a reallocation alone and a clean empty window.
Then check a second build with a balanced boxed value created and dropped
inside the callback on the second reply stall. The script requires exactly
one allocation and one free at index 7 and status 2. A compiler error,
panic or optimized-away control fails the replay.

## Safety and scope

Rust's [GlobalAlloc contract](https://doc.rust-lang.org/1.88.0/std/alloc/trait.GlobalAlloc.html)
requires an unsafe implementation. Only the test executable wraps
[System](https://doc.rust-lang.org/1.88.0/std/alloc/struct.System.html).
It forwards each operation unchanged, including null results and the
original ownership rules. The wrapper adds only static integer atomics
to the allocator path. See the [independent review](../../../docs/audits/experiments/allocation.md) of that boundary.
Miri was unavailable on the installed stable toolchain.

This detects calls reaching that allocator in these binaries. Optimizers
can eliminate allocations. Direct system allocation, other allocators,
foreign runtimes, lazy binding, waits and device activity escape this
check. Only the synthetic full-demand schedule and modeled slot flags
are covered. The event rejection tests run separately without counting.
There is no hardware, real queue, native backend or deadline evidence.

## Local replay · 2026-12-21 UTC

Base `439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c` plus these probe files.
Debian 13, Linux 6.18.64 x86_64, Bash 5.2.37, rustc 1.88.0
(6b00bc388, LLVM 20.1.5), rustfmt 1.8.0-stable, Clippy 0.1.88.

- `bash tests/f06/allocation/run.sh` passed. Both profiles recorded zero
  entries for all four methods on every callback including all first
  visits. Both detected each independent control and rejected the planted
  pair as specified. All 16 entries verified in
  `target/f06/allocation.fQe4i576/SHA256SUMS`. Both baseline logs had
  SHA-256 `83b68cabe35c3860770e11928d0e547f2f53fc6c9c489d0ed58d574933224348`.
  Both rejection logs had SHA-256
  `76e71132f16c99e9b4edc3ddd714a6bfcf91c48b9971fa7eff4acd696a50bf8d`.
- `bash tests/f06/run.sh --check` passed formatting, lint, six tests per
  profile and the GNU objdump 2.44 leaf check. All five entries passed
  `sha256sum --check target/f06/run.9CGBuWMO/SHA256SUMS`. The timing
  binary and disassembly hashes matched the historical observation.
- `python3 tests/f06/test_validate.py -v` passed seven report tests on
  Python 3.12.14. No timing or device trial.
