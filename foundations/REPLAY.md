# Verification record · first Cargo project

R1–2, I.01–04, Phase 0 starter trial only. This extends the curriculum
without changing the M2 pilot. It supplies no pacing decision, continuous
I.01–18 replay, supported-platform or publication claim.

2026-12-21 UTC. Tested sources at `5b82d420cfdf4022a4cb37a663a8001989cd78b3`,
base `462b356`. Debian 13 x86_64-unknown-linux-gnu, Bash 5.2.37,
CPython 3.12.14, rustc 1.88.0 (6b00bc388), LLVM 20.1.5, Cargo 1.88.0
(873a06493), rustfmt 1.8.0-stable and Clippy 0.1.88. See
[Rust tool terms](https://github.com/rust-lang/rust/blob/1.88.0/COPYRIGHT)
and [Python terms](https://docs.python.org/3.12/license.html). Only
standard libraries. No external packages or feature switches.

After the [setup](README.md), from the checkout root run
`python3 foundations/verify.py`. The [verifier](verify.py) creates
a fresh temporary `tone` package outside the workspace. It runs
`cargo +1.88.0 new --bin --edition 2024 --vcs none --offline tone`,
generates its lock offline, checks it contains just `tone` 0.1.0 and
verifies it stays unchanged. The observed SHA-256 values were

- `Cargo.toml` · `8a9091b677f3c102a8eca9fb7555d1f060669bfd0f4c5c72a0982efc6cb9b0e9`
- `Cargo.lock` · `e46211cf45083c9c6e1030c85ad8409f874648c4def7a42423cb94e5dcb2b289`

The trial replaces only `tone/src/main.rs`. The verifier checks unique
whole-file anchors. Its temporary project including `target/` is discarded.
V01–04 passed on each runnable starter, wrong edit and answer with
formatting, locked offline all-target check and Clippy with warnings
denied, binary test harness and debug and release runs. The Rust harness
contains zero tests. The Python output checks supply the behavioral tests.
No library, doctests, device, native code integration or publication path.
V05 covers source markers only. V08 covers displayed values at six
fractional digits on the observed toolchain only. Rust's
[sine precision](https://doc.rust-lang.org/1.88.0/std/primitive.f32.html#method.sin)
can vary across platforms. No bitwise claim.

| Task and class | Source and anchor | Check and actual result |
|---|---|---|
| I.02 generated binary | Cargo default | Greeting passed, deliberate `tones` target failed, restoring `tone` passed |
| S runnable | [starter](sample.rs) and [answer](answers/sample.rs), `sample` | Initial 0.25 and wrong 0.125 rejected against 0.5, answer accepted |
| G compile-fail | [immutable](immutable.rs), `gain` | V06 exit 101, sole E0384 primary at 10:5–15 and binding 8:9–13 in `src/main.rs`. Recheck with `--message-format=json` passed after only adding `mut` |
| G runnable | [repair](gain.rs) and [answer](answers/gain.rs), `gain` | Initial and wrong probe values failed, answer matched all [three lines](answers/README.md) |

A separate Bash replay used the [learner commands](README.md) and edits
in one new temporary project. Both output checks rejected the unmodified
starters even with solutions present. Corrected edits passed.
**AUD-I04-ENTRY-01.** A pipeline could validate output despite a failed
producer. The revised instructions use file redirection and `&&`.
In a disposable Task G solution, add a panic after the last print.
With correct output on disk both revised commands returned 101 and
printed no checker success message. This diagnostic mutation belongs
to verification only. Online installation, editor setup, other hosts
and new human trials remain untested.
