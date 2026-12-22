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

## Continuous extension through I.08

2026-12-21 UTC. Sources and checker at
`58301e0b1dcb2ca463961378e63eefb79b3048be`, base `3698042`, same
toolchain and host above. From the checkout root after setup run
`python3 foundations/verify.py`. The earlier trial now continues
in the same generated package through [I.05–08](FRAMES.md). At I.07 it
copies the [supplied writer](../pilot/guide/writer.rs) beside the entry
point. Writer SHA-256
`8006aca4d0ba9e8c835776d64c414c58fa1dff6dada114c2f09d3aa993fbe9ce`.

The full verifier exited 0. V01–04 ran as above on each runnable
starter, wrong edit and answer. The V05 listing anchors below enclose
each entire source. Terminal values are formatted observations.
V08 compares every decoded 16-bit PCM count against an independent
four-value cycle and checks both endpoints and the interior of the
gated file. No device, playback, publication or new learner trial.

| Task and class | Source and anchor | Observed controls |
|---|---|---|
| U runnable | [starter](units.rs) and [answer](answers/units.rs), `units` | 32,767 accepted, 32,768 rejected with cast −32,768. Changing just the integer left 440 Hz, failing the 880 Hz goal. |
| W compile-fail | [failure](semicolon.rs), `shape` | V06 exit 101 with sole E0308 primary at 2:21–24 in `src/main.rs`. Removing only the trailing semicolon restored the same locked offline JSON check. |
| W runnable | [repair](shape.rs) and [answer](answers/shape.rs), `shape` | +0.125 and wrong zero differed from required −0.125. |
| T runnable | [starter](render.rs) and [answer](answers/render.rs), `render` | Missing directory caused creation failure. After repair, 480 and 960 frames with peak 4,096 both differed from 960 with peak 2,048. |
| B runtime failure | [bad bound](past_end.rs), `buffer` | Exit 101 at index 4 with length 4. Changing only the stop comparison repaired it. |
| B runnable | [repair](buffer.rs) and [answer](answers/buffer.rs), `buffer` | Four frames and a five-frame variant selecting the last tied peak (index 3) differed from five frames with first peak at 1. |

Two checks challenge the supplied answers separately. The learner
commands use only the requested stimuli. Inspect the edits as well.

- **AUD-I07-GATE-01.** Shift phase by one frame to put +2,048 at the
  raw opening. The gated opening must still equal zero. The normal
  phase supplies a nonzero final sample.
- **AUD-I08-PEAK-01.** Replace the negative cycle value with −0.125.
  Require magnitude 0.125 at index 3 to distinguish a signed maximum.

A second fresh Bash replay followed the printed commands and edits
continuously from I.01 through Task B. Unmodified starters failed their
respective goals. The edits passed. Repeating the completed render with
the files still present failed with an existing-file error and left both
SHA-256 values intact. The manifest and lockfile were unchanged.
