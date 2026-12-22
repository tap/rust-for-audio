# Verification record · first Cargo project

The records below follow the project in order. See the
[Volume I replay](#volume-i-replay)
for the latest result. Earlier observations apply to the revisions
named in each section.

## First four lessons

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

## Continuous extension through I.16

2026-12-22 UTC. [I.13–16](STATE.md) uses sources and verifier at
`c62c5d9b611b8b16b99cbe103248116fc6c24d56`, base `52c9b3b`. Same
Debian host and Rust 1.88.0, edition 2024, Python 3.12.14 and offline
tool setup as above. No additional dependencies. Run
`python3 foundations/verify.py` at the checkout root. The verifier
uses one temporary project, preserving the lock and writer. It reruns
the I.07 answer before I.15 to recreate both outputs after cleanup
between earlier tests. The learner instead keeps the files.

A focused rerun of the verifier passed with a fresh package, the I.07
writer and render, and all four new tasks. It skipped the intervening
exercises. V01–05 and V08 follow the I.12 procedure. Each starter, incorrect edit
and answer has a distinct trace in debug and release, using exact
dyadic inputs and integer counts. Each instructor test runs with its
corresponding answer in both profiles. V06 checks the sole compiler
error and every span in `src/main.rs`. Expected failures exit 101
and each repair exits 0.

| Task and class | Source and anchor | Observations |
|---|---|---|
| Q compile-fail | [partial move](partial.rs), `phase` | E0382 at 63:27 after move at 60:17. Consume the separate take. |
| Q runnable | [repair](phase.rs), [answer](answers/phase.rs), `phase` | Restart at 0 or ¼ produced 0 or 0.125 FS at index 2. Continuation produced 0.25 FS. [All five cuts](answers/check_phase.rs) preserve phase with an eighth-cycle step. |
| N compile-fail | [missing waveform](incomplete.rs), `note` | E0004 at 13:11. Supply the square-wave arm. |
| N runnable | [repair](note.rs), [answer](answers/note.rs), `note` | Starter reopened on a late release. Inverting the comparison silenced the wrong key. [Another key pair](answers/check_note.rs) checks replacement and idle state. |
| R runnable | [starter](recover.rs), [answer](answers/recover.rs), `recover` and [module](pcm.rs), `pcm` | `AlreadyExists` and false success both missed `saved false`. [Fresh path](answers/check_recover.rs) checks a new write, collision, missing parent and invalid lengths. |
| E compile-fail | [second call](twice.rs), `envelope` | E0382 at 24:22 after consuming call at 23:18. Remove the second call. |
| E runnable | [repair](envelope.rs), [answer](answers/envelope.rs), `envelope` | Constant half and quarter gain each missed two samples. Split and whole modulation agreed. [Nonzero start](answers/check_envelope.rs) checks parity and an empty block. |

For R, Python independently read the fresh 50-byte WAV and checked
mono 48 kHz, 16 bits, three counts −32,768, 0 and 32,767. The
existing I.07 bytes stayed intact. Missing file and truncated frame
produced `NotFound` and `UnexpectedEof`. Stereo, an excessive byte
declaration and trailing data produced `InvalidData`.

- **AUD-I15-LIMIT-01.** A malformed length alone missed a one-frame
  limit change. With consistent size fields, 48,000 frames succeeded,
  48,001 gave `InvalidData` on read and `InvalidInput` on write.
- **AUD-I15-PEAK-01.** The symmetric I.07 trace hid a signed-maximum
  mistake. The 48,000-frame test starts with 1, −32,768 and continues
  in silence. The displayed magnitude must be 32,768.

No new human or device trial, published book, other host or arbitrary
WAV compatibility claim. The supplied module handles the specified
fixed format only.

## Continuous extension through I.20

2026-12-22 UTC, base `e673512`, same Debian x86-64, Rust 1.88.0
and CPython 3.12.14 setup above. From the repository root,
`python -u foundations/verify.py` exited 0. One fresh offline project
carried all 20 lessons, including the I.07 and I.15 files, with an
unchanged lockfile. The run began on
`fd8508c4166df4d0e9b855434e6ba1ff8e6c3b7a`. The only code change
during replay added a stage-order assertion before the I.19 test was
read. The tested sources match `7bd63ecbf8af719d95d8ec35fe4a04a65fc4eb9c`.

V01–05 and V08 cover the runnable variants as in I.13–16. Each
instructor test passed in both profiles. V06 compared the sole compiler
error, primary and related spans in `src/main.rs` using the pinned Cargo
JSON check. Each failure exited 101, each single repair exited 0.
`rustc +1.88.0 --explain` succeeded for all four codes.

| Task and class | Source and anchor | Observations |
|---|---|---|
| M compile-fail | [consumed](consumed.rs), `meter` | E0382 at 44:17 after move at 40:10, binding at 26:9. Save length first. |
| M runnable | [repair](meter.rs) and [answer](answers/meter.rs), `meter` | Zero visits and a non-inverting pass missed two visits and a silent mix. [Meter test](answers/check_meter.rs) checks empty, DC and asymmetric inputs. |
| C compile-fail | [missing](missing.rs), `stage` | E0046 at 9:1 with missing requirement at 3:5. Supply the gain method. |
| C runnable | [repair](stage.rs) and [answer](answers/stage.rs), `stage` | Default clear left 0.052734375 FS on silence. Reset to 0.5 gave 0.375 FS. [Clear test](answers/check_stage.rs) checks both poles and gain. |
| H compile-fail | [unbound](unbound.rs), `runner` | E0599 at 28:20. Require `S: Stage`. |
| H runnable | [repair](runner.rs) and [answer](answers/runner.rs), `runner` | Double gain and reversed stages left pole states of 0 and 0.140625. Correct state was 0.0703125. [Order test](answers/check_runner.rs) also checks a noncommuting offset. |
| D compile-fail | [mismatch](mismatch.rs), `port` | E0271 at 40:18. Pass the owned vector. |
| D runnable | [repair](port.rs) and [answer](answers/port.rs), `port` | Inclusive and reversed comparisons both missed [true, false, false]. [Port test](answers/check_port.rs) checks both signs and exact boundaries. |

For M, the CLI checks the exact displayed RMS, 0.3952847 FS. The
instructor test compares the computed RMS to √(5/32) within
0.000001 FS. The given values are short, finite test signals.
No claim for arbitrary ranges, lengths or accumulation error.

**AUD-I19-ORDER-01.** Processing one frame at a time through both
stages could preserve outputs and state while violating the whole-block
schedule. The new instructor-only test shares a call log. In a
temporary concatenation of the H answer and test, replacing the two
passes with one loop over `block.chunks_mut(1)` that calls both
runners on each chunk failed with [1, 2, 1, 2] instead of [1, 1, 2, 2].
`rustc +1.88.0 --edition 2024 --test wrong_order.rs` succeeded and
`./wrong_order` exited 101. The unmodified test passed.

A separate CLI check built each starter and answer with
`rustc +1.88.0 --edition 2024` and supplied stdout to the
[printed checks](STAGES.md). All four starters failed and all
answers passed. No new human, hardware, cross-platform or release
trial.

## Volume I replay

2026-12-22 UTC · I.01–26 · base `665a2f66319eb9c22a6ac0650187dd21004ed030`.
Debian 13 x86_64-unknown-linux-gnu, CPython 3.12.14, Rust 1.88.0
(6b00bc388), Cargo 1.88.0 (873a06493), rustfmt 1.8.0 and Clippy 0.1.88.
See the tool terms in [First four lessons](#first-four-lessons).
No external Rust packages, device or prior volume required.

From the checkout root, run `python3 -u foundations/verify.py`.
At `5a8d05b1a32ee4b221018b39590c8bafcad1ac11` this passed from
a new Cargo project through Task Y. The greeting, sample, expected
failures, repairs and correct outputs ran in sequence. I.24 extended
the same project with a local library and regenerated the lockfile
once. I.26 left that lock unchanged. See the focused evidence for
[I.21–23](answers/EFFECTS-REPLAY.md) and [I.24–25](answers/LIBRARY-REPLAY.md).

### Glass Harbor

At `e2399a1fec173c1f02c90f825baedb6b0a1ab64b` a focused rerun
of [the capstone checker](harbor_check.py) also covered Task Z.
The full command above now includes both tasks. To verify your own
files from the completed project, run the commands in
[I.26](CAPSTONE.md). The checker uses `cargo +1.88.0` with
`--locked --offline` for checks, tests and runs. It checks formatting,
all workspace targets and all-feature Clippy with warnings denied
for each mix. Both debug and release gave the following results.

- **Y.** With the [starter](harbor/main.rs), the WAV lacked its
  echo tail. With gain 0.5, it failed the level check. Each failed
  only `echo_arrives_once` and `carry_state_over_bar_lines` with
  Cargo status 101. The [answer](answers/harbor.rs) passed all seven
  binary tests and the library and documentation tests. A second
  write failed and left the first file unchanged.
- The first 21,600 frames matched the dry signal. Thereafter the
  dry PCM count plus 3/8 of the count 21,600 frames earlier predicted
  the output within 1.19 counts, allowing for rounding of both source
  counts and the final output. The 950,400-frame mono PCM16 render
  at 48 kHz peaked at −11,136 counts at frame 187,835.
- **Z.** The checker rejected an unchanged ending and B4. The A4
  variant preserved the original file and first differed at frame
  878,402. See the [worked calculations](answers/CAPSTONE.md).

| WAV | SHA-256 of header and samples |
|---|---|
| Original | `b9ec824f36e8650f206f9998f4abd80027e381e0dfc2c16ebb6eabf362c9f220` |
| A4 ending | `f15430bcf5d0b7bafe14889f86c4513198144103851912129be47585ccb767ed` |

See the [independent review](../docs/audits/experiments/volume1.md)
for a second calculation of the samples. This verifies offline behavior
on the stated host. Listening, learner pacing, device timing and
[release replay](../docs/PEDAGOGY.md#independent-release-replay)
remain separate.
