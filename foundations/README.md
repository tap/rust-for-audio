# From an empty terminal to a gain probe

How can a temporary polarity inversion leave the output gain unchanged?
Use **one** project for I.01–04. Start with C++ and DSP experience and no
Rust. Finish with three measurements in the terminal. Everything runs
offline after setup. No sound card, playback, or prior pilot required.

## I.01 · Create the project

Start in the checkout root in Bash on x86-64 Linux. A shell runs commands
in a working directory. `pwd` prints it and `cd` changes it. Run one line
at a time and stop on any unexpected error. The [setup guide](../docs/PILOT_SETUP.md)
covers the linker, Python 3.12 and [rustup](https://rustup.rs/). Complete
its tool preparation and preflight only. Rustup selects a toolchain. Here
`+1.88.0` explicitly selects our compiler and Cargo build tool, even
outside this checkout.

```bash
pwd
command -v cargo
rustc +1.88.0 --version
cargo +1.88.0 --version
```

Expect a path to Cargo and version 1.88.0 from both tools. If the shell
cannot find Cargo, reopen Bash after following rustup's shell setup,
return to the checkout and repeat. The shell searches directories in
`PATH`. Check the selected compiler before blaming the source.

Save the packet location in a shell variable. `$(...)` inserts command
output and quotes keep paths with spaces intact. `mktemp -d` creates a
fresh temporary directory. Keep this shell open and save your project
elsewhere before temporary storage is cleaned up.

```bash
PACKET="$(pwd)/foundations"
LAB="$(mktemp -d)"
cd "$LAB"
cargo +1.88.0 new --bin --edition 2024 --vcs none --offline tone
cd tone
pwd
```

`new` creates a binary package called `tone`. The 2024 edition selects
language rules independently of compiler version. We skip version control
initialization and network access. The printed path should end in
`/tone`. Open that folder in a text editor. An optional
[rust-analyzer](https://rust-analyzer.github.io/book/installation.html)
extension can show diagnostics in your editor. Use the terminal for
the versioned checks.

## I.02 · Find the executable

Stay in `tone` from here on. `cat` prints a text file. Inspect the
generated manifest and source, leaving both unchanged.

```bash
cat Cargo.toml
cat src/main.rs
cargo +1.88.0 generate-lockfile --offline
cat Cargo.lock
```

The manifest describes the package. Its empty dependency section means
there are no extra libraries to fetch. The lockfile records the resolved
packages, just `tone` here. Cargo discovers `src/main.rs` as the root of
a binary **crate**, one Rust compilation unit. This gives Cargo a build
**target** named `tone`. Like a CMake executable target it has a name,
but Cargo infers it from this package's layout.

Predict the greeting from the quoted text. `--locked` forbids lockfile
changes. Select the binary explicitly. Check types, build the executable,
run it, then run the test harness.

```bash
cargo +1.88.0 check --locked --offline --bin tone
cargo +1.88.0 build --locked --offline --bin tone
cargo +1.88.0 run --locked --offline --bin tone
cargo +1.88.0 test --locked --offline --bin tone
```

Expect `Hello, world!` and zero tests. The harness has no assertions yet.
The default development build puts the executable at `target/debug/tone`.
A release run uses optimization and `target/release/tone`. Try replacing
the last `tone` in the check command with `tones`. Which name is missing?
Restore the target and rerun. Identify the source file you will edit.

## I.03 · Predict a sine sample

Use a quarter cycle of a positive-going unit sine. Scale by 0.25 full
scale (FS). This is one mono amplitude at a specified phase. There is no
sample clock, delay or stored state.

Read [sample.rs](sample.rs) from top to bottom. The paired slashes
introduce comments. The anchor comments mark the tested listing.

- `use` brings a name into scope. Follow the `::` path from the standard
  library through the 32-bit float constants to π/2 radians.
- `fn main()` names the entry function. Empty parentheses mean no
  parameters. Braces enclose its body. We write other functions at I.06.
- The dot calls `sin()` on the constant. Rust infers the result type
  from that method. `*` multiplies by a literal whose `_f32` suffix
  specifies the same type. Revisit method receivers at I.13.
- `println!` is a formatting macro. The bang marks its invocation.
  Parentheses enclose the arguments. Within the quoted format string,
  `{:.6}` requests six fractional digits for the float after the comma.
  The macro prints a newline. The semicolon ends the statement.

Predict the printed line before running. `cp` copies a file **over**
the generated entry point. Keep editing that same destination.

```bash
cp "$PACKET/sample.rs" src/main.rs
cargo +1.88.0 run --locked --offline --bin tone
```

**Task S.** Explain the sign and magnitude. Double only the peak multiplier
in `src/main.rs`, keeping the type and formatting. Predict the new line.
Run the command above again without copying. Then check your result.
Here `>` writes the program's output to a file, replacing its contents.
`&&` runs the next command only after success. The `<` feeds that file
to our supplied Python checker. It compares exact lines and reports a
mismatch. A matching printout alone cannot verify how you calculated
the value, so also explain your source edit. Test design returns at I.25.

```bash
cargo +1.88.0 run --locked --offline --bin tone > sample.txt && python3 "$PACKET/verify.py" sample < sample.txt
```

## I.04 · Keep the output gain intact

The next snapshot deliberately restores the original 0.25 peak. Save
your Task S edit first. Inspect [immutable.rs](immutable.rs).

- `const PEAK: f32` declares a typed constant with a compile-time
  initializer after `=`. Inside the function, `let` introduces a local
  binding. Its type follows from the initializer. A binding is immutable
  by default. Use `let mut` when later assignment is required.
- Assigning to an existing name uses `=` without `let`. A new `let` can
  instead **shadow** a name. In the inner braces the right-hand side
  reads the outer gain and unary minus flips its sign. The new binding
  hides the outer one until the block ends. In C++, a local variable
  name is already in scope in its own initializer. Translating this
  shadowing expression literally would change which variable is read.

Which line first tries to change an existing binding? Test the prediction.

```bash
cp "$PACKET/immutable.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0384
```

**Expected failure.** Find E0384 and the carets under the second assignment.
Trace back to the first binding. Add `mut` after the first `let` that
binds `gain`. Leave the inner binding immutable. Predict dry, probe and
wet values, then inspect the repair against [gain.rs](gain.rs).

```bash
cargo +1.88.0 check --locked --offline --bin tone
cargo +1.88.0 run --locked --offline --bin tone
```

**Task G.** Keep phase, peak, dry level and all print statements unchanged.
Set the final outer linear gain to ¼. Inside the block derive the probe
gain from that outer gain, with opposite polarity and half its magnitude.
Predict all three lines. Check both profiles.

```bash
cargo +1.88.0 run --locked --offline --bin tone > gain.txt && python3 "$PACKET/verify.py" gain < gain.txt
cargo +1.88.0 run --locked --offline --bin tone --release > gain.txt && python3 "$PACKET/verify.py" gain < gain.txt
```

Which gain is visible at each print? Explain why assignment and shadowing
are different. Compare the [worked answers](answers/README.md) after
both attempts. Keep your final project. Continue to [I.05–08](FRAMES.md) in this same shell to represent
levels in counts, write a tone and fill your first buffer.

[Replay notes and boundaries](REPLAY.md) · [Cargo targets](https://doc.rust-lang.org/cargo/reference/cargo-targets.html)
· [Float methods](https://doc.rust-lang.org/1.88.0/std/primitive.f32.html#method.sin)
· [Formatting](https://doc.rust-lang.org/1.88.0/std/fmt/)
· [Variables and shadowing](https://doc.rust-lang.org/book/ch03-01-variables-and-mutability.html)
