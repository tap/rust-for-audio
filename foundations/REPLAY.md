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

## Continuous extension through I.12

2026-12-22 UTC. Sources and checker at
`dcab669c83c2bdb425816fc65e35d43ee4d5d2a5`, base `f5eb158`. Same
host and Rust and Python tools as above. From the checkout root
`python3 foundations/verify.py` exited 0, including [I.09–12](BORROWS.md)
in the same temporary package. The writer stays on disk and the lock
is unchanged. The [optional C++17 comparison](../pilot/guide/move.cpp)
also exited 0 with the [stated commands](BORROWS.md) on Debian
G++ 14.2.0-19 ([terms](https://gcc.gnu.org/onlinedocs/libstdc++/manual/license.html)).
No new dependencies, audio I/O, human trial or release claim.

V01–04 and V05 as above for each runnable variant and listing.
V06 uses `cargo +1.88.0 check --locked --offline --bin tone --message-format=json`
before and after the single repair. Each failure exited 101 with the
sole error and related locations below in `src/main.rs`. The verifier
compares the full span list including column ends. Each repair exited 0.
V08 uses exact printed traces for these dyadic inputs on this toolchain.

| Task and class | Source and anchor | Observed controls |
|---|---|---|
| O compile-fail | [move](moved.rs), `owner` | E0382 at 6:18 after move at 5:18, binding at 3:9. Read length through the new owner. |
| O runnable | [repair](owner.rs) and [answer](answers/owner.rs), `owner` | Monitor opening +0.015625 and inverted −0.03125 both missed +0.03125. Master opening stayed zero. |
| L compile-fail | [overlap](overlap.rs), `borrow` | E0502 at 15:16 between shared borrow 14:16 and use 16:27. Move the print ahead of the exclusive borrow. |
| L runnable | [repair](borrow.rs) and [answer](answers/borrow.rs), `borrow` | Quarter gain and editing a clone both missed caller values +0.25, −0.125. Empty length stayed zero. |
| P runnable | [starter](planes.rs) and [answer](answers/planes.rs), `planes` | Muting the left or only the first right failed. Both right samples zeroed in the answer and the odd input left the result intact. |
| F compile-fail | [scratch](dangling.rs), `frame` | E0515 at 4:5 with borrowed local at 4:6. Return the input prefix directly. |
| F runnable | [repair](frame.rs) and [answer](answers/frame.rs), `frame` | First pair and one-sample offset both missed second frame [0.25, −0.5]. |

The terminal checkers see only printed values. The full replay also
appends one instructor test at a time to the appropriate answer and
runs formatting, Clippy and locked offline binary tests in debug and
release. Each reported one pass. Supplied test syntax waits until I.25.

- [L](answers/check_borrow.rs) checks signed gain on three samples,
  pointer and capacity before and after, plus empty input. Inspect the
  loop separately for temporary allocations.
- [P](answers/check_planes.rs) checks empty and three-frame layouts,
  odd lengths and unequal lengths with untouched sentinels.
  **AUD-I11-SHAPE-01.** The first version missed an oversized output.
  Changing the length comparison from `!=` to `<` now fails the added
  four-input, six-output assertion. A disposable concatenation of the
  mutated answer and test compiled with `rustc +1.88.0 --edition 2024 --test`
  exited 101 when run.
- [F](answers/check_frame.rs) compares the returned address and length
  with the middle pair of three frames. The last pair deliberately
  duplicates the middle values, so a value comparison could miss it.
