# I.21–23 · Focused offline replay

2026-12-22 UTC, base `665a2f6`, listings, tests and checker at
`dab916c4c561cf7beb11b77ad7e4f466f771049a`. Host
`x86_64-unknown-linux-gnu`, rustc 1.88.0 (6b00bc388), Cargo 1.88.0
(873a06493), rustfmt 1.8.0, Clippy 0.1.88, CPython 3.12.14.
See the [official references](../EFFECTS.md) and [earlier replay](../REPLAY.md).

Run the complete checker from the repository root with
`python3 foundations/verify.py`. This focused run exercised its
I.01–02 setup and I.21–23 in one disposable project. To repeat that
subset with the stated revision, omit the following two ranges of
[verify.py](../verify.py) in memory and keep the same file path.
The start is inclusive and the end exclusive in both cases.

- From `sample = listing(` to `def repair(`.
- From `owner = repair(` to `delay = repair(`.

The focused run exited 0 with the lockfile unchanged. For V01–05 and
V08 each runnable starter, wrong edit and answer passed formatting,
checking, Clippy with warnings denied and Cargo test. Both debug and
release runs gave the expected output for each variant. Instructor
tests on the answers passed in both profiles. All sample comparisons
here use exact, short binary fractions. V06 checked the sole error
and all its primary and related spans in `src/main.rs` with
`cargo +1.88.0 check --locked --offline --bin tone --message-format=json`.
Each failure exited 101, each single repair exited 0.
`rustc +1.88.0 --explain` succeeded for E0308 and E0382.

| Task and class | Source and anchor | Observations |
|---|---|---|
| A compile-fail | [Length](../length.rs), `delay` | E0308 at 26:30, expected type at 26:19. Construct the two-slot delay. |
| A runnable | [Repair](../delay.rs) and [answer](delay.rs), `delay` | The impulse at frame 1 and a half-strength impulse at frame 2 both missed +0.5 FS at frame 2. The wire returned −0.25 FS. [Ring test](check_delay.rs) exercises two lines at each length from 0 through 3. |
| V compile-fail | [Concrete box](../concrete.rs), `rack` | E0308 at 35:36 with the expected type at 35:27. Use the trait object for the clipper. |
| V runnable | [Repair](../rack.rs) and [answer](rack.rs), `rack` | First stage only gave 0.25 then 0.125. Reversed loops gave 0.0625 then 0.125. The goal was 0.125 then 0.0625. The fixed pair gave 0.0625 in each case. [Rack test](check_rack.rs) covers an empty rack and a stateful three-stage rack. |
| K compile-fail | [Moved owner](../moved_knob.rs), `shared` | E0382 at 33:23 after the move at 28:17, binding at 24:9. Clone the handle. |
| K runnable | [Repair](../shared.rs) and [answer](shared.rs), `shared` | A rejected edit changed 0.5 to 0.25. Logging the old value instead recorded 0.5 on retry. Correct history was [0.75]. [Control test](check_shared.rs) exercises an exclusive conflict with existing history and repeated updates. |

## Which defects could pass the terminal check?

Built each runnable starter and answer with
`rustc +1.88.0 --edition 2024` and sent stdout to the corresponding
[terminal check](../EFFECTS.md). All three starters failed and all
three answers passed. The following edits to temporary copies of the
answers **also passed** those terminal checks. Each copy included the
corresponding instructor test. Compiling it in a disposable directory
with `rustc +1.88.0 --edition 2024 --test mutant.rs` succeeded.
Running `./mutant` then caught each defect and exited 101.

- **A.** Change the wire condition to `N <= 1`. The one-frame line
  returned −0.5 where the test required initial silence.
- **V.** Iterate over `stages.iter_mut().take(2)` in both loops.
  The third stage was skipped. The second call returned −0.375
  instead of −0.25.
- **K.** Append only when the new value differs from the current
  gain. The second 0.25 entry disappeared.

These probes cover the listed finite examples. They provide no
evidence about device timing, other hosts, concurrent control,
a human lesson trial or a complete volume replay.
