# The Audio Compiler · Volume IV

Start with [IV.01](src/01.md). In this independently runnable volume a
validated editor expression becomes a typed audio instruction sequence.
Run one numbered test per lesson. Keep [the answers](answers.md) closed
until you have made your prediction. Revisit the same expression in
[IV.34](src/34.md) while a bad edit is pending.

## Start from the text export

Use Bash in a writable copy of `book/volume-4` on x86-64 Linux GNU.
Install Rust 1.88.0 through rustup, rustfmt, Clippy, the host linker and
Python 3.12 before working offline. Use standard unmodified toolchain
settings without flags, cross-compilation, wrappers or untrusted Cargo
configuration. Use [the setup guide](../../docs/PILOT_SETUP.md) for tool
preparation only. The exercises use trusted local source and no device.
The [two-crate workspace](lab/Cargo.toml) needs no external packages.

```bash
python3 -I first.py
bash run.sh '(gain(4)|delay(2))'
bash run.sh lesson 01
```

The first command checks the exact bytes in [start.expr](start.expr)
and predicts the trace independently before Cargo runs. The second
compiles an expression for the four-frame input in IV.01 and prints
a JSON array of samples. Each invocation starts fresh. A rejected
expression exits 2. In lesson mode the runner selects a single release
test. An absent or ambiguous test fails the command.

## Sources and checks

| Lessons | Runnable listing anchors | Check |
|---|---|---|
| IV.01–06 | [first](first.py), [cli](lab/src/main.rs), [tree, tokens, recursion, check](lab/src/language.rs) | [frontend](lab/src/lessons.rs) |
| IV.07–10 | [reference, lower, execute](lab/src/machine.rs) | [lowering](lab/src/lessons.rs) |
| IV.11–16 | [scale, block, state](lab/kernel/src/lib.rs), [inspection](inspect_kernel.py) | [linked](lab/src/lessons.rs) |
| IV.17–22 | [inspection](inspect_kernel.py), [fixed kernels](lab/kernel/src/lib.rs) | [evidence](lab/src/second.rs) |
| IV.23–25 | [execute](lab/src/machine.rs) | [contract](lab/src/second.rs) |
| IV.26–30 | [job, install, resume](lab/src/studio.rs) | [handoff](lab/src/second.rs) |
| IV.31–34 | [install](lab/src/studio.rs) and [lower](lab/src/machine.rs) | [capstone](lab/src/second.rs) |

The lesson number follows `iv_` in each test. The project uses the
editor's compact grouped mono subset. The independent Rust parser
accepts integer eighth gains from −8 to 8 and delays of 1 to 8 frames,
up to 31 nodes, depth 8 and 1,024 graphic ASCII bytes. Text import
does not recover session IDs. The test language excludes branches,
poles, foreign handles and arbitrary source. The supplemental reports
outside this directory refer to the full repository. They are separate
from the replay. No other volume's build is required.

## Author replay · 2026-12-23 UTC

From this directory run the [suite](verify.sh).

```bash
bash verify.sh
```

Debian 13 x86_64-unknown-linux-gnu, CPython 3.12.14, rustc 1.88.0
(6b00bc388), LLVM 20.1.5, Cargo 1.88.0 (873a06493), Clippy 0.1.88,
rustfmt 1.8.0-stable. See the [Rust notices](https://github.com/rust-lang/rust/blob/1.88.0/COPYRIGHT),
[Python terms](https://docs.python.org/3.12/license.html) and system
toolchain notices. No upstream Catenae material is included.
The Cargo lockfile SHA-256 is
`02421a7210b95cd89e143f547086f1e471e39aabca383b46044c1915d122f593`.

- At `10e04348343faf9cdfe0d6ffd80b280ab8057bcc` the reference, frozen
  build, format, lint and all 34 tests passed in their selected modes.
  The suite exercises every numbered test in debug and release.
  Both doc-test targets had no examples. The malformed spelling
  failed with status 2. All printed lesson command blocks at
  `9eaa95d8d824ba9b2f724d2cd5a0886a49b5300b` also ran successfully.
- Separate disposable edits with the same release lesson commands
  confirmed that wrong gain (01), both excessive simplifications (10),
  missing reset (16) and missing cursor transfer (29) failed assertions.
  Adding a subnormal (14) and superseding an invalid job (26) passed.
  The negative gain in IV.34 failed with the old prediction and passed
  with the changed last pair. The supplied capstone reports
  [0, 0, 0.25, −0.125] and then [0, 0, 0.125, −0.0625].
- **AUD-IV19-ASM-01.** Independent review found a misplaced vector
  multiply could pass the original text check. The revised inspector
  at `ade289ba13250d447a25936bdd694da322ee9b9b` checks packed and
  scalar multiplies inside the block symbol. Running
  `python3 -I inspect_kernel.py` passed and rejected both misplaced
  instructions as well as the changed arithmetic flag. These pattern
  checks are tied to the pinned compiler. They make no general claim
  about executable safety.

The runnable compiler executes an instruction plan in Rust. The fixed
ahead-of-time kernels use a separate local crate. The C convention is
used only for typed scalar calls between Rust crates. No unsafe Rust,
foreign calls, generated native invocation, live publication, hardware
qualification or authorization for distribution. The [F03 definition
study](../../tests/f03/README.md), [F04 target blockers](../../docs/audits/target/REVIEW.md)
and [F01 permissions](../../tests/f01/README.md) retain their independent
limits. Actual Catenae compilation and execution through ORC, end-to-end
binding and lifetime evidence, packaged replay, concurrency verification,
reviewed device performance and a human reading trial remain open.
