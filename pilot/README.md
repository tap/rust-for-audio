# M2 pilot · How much Rust does one filter need?

This short trial is for an experienced C++ DSP engineer starting Rust. It samples three jumps through Volume I and uses **replacement snapshots**. The aim is to learn where the preparation falls short. Keep the [trial record](TRIAL.md) open. Before each run write a prediction and a reason. Mark any help. Leave the solutions and automated verification script closed until you have recorded all attempts. No speakers or headphones are needed.

## Entry A · Empty editor to I.03

Use x86-64 Linux, Bash, Python 3.12, a C++17 compiler and a linker. Install [rustup](https://rustup.rs/) from the Rust project and follow its instructions for your shell. Open an editor and a terminal at the repository root. Bash resolves a program name using the directories in `PATH`. If a tool is missing, check `command -v rustup`, open a new shell with the installer’s environment and repeat the version check. A shell command starts with the tool name. Spaces separate arguments. Run one line at a time.

```bash
rustup toolchain install 1.88.0 --profile minimal --component rustfmt,clippy
rustc --version
cargo --version
pwd
```

Confirm 1.88.0 here. The repository pins this toolchain. After installation everything else runs offline. Use a fresh directory for each trial. `pwd` prints your current directory. `mktemp -d` makes a new temporary directory, `$(...)` captures its name and `LAB` stores it for this shell. Double quotes keep paths together. `cp` copies the named source to your own destination.

```bash
LAB=$(mktemp -d)
cargo new --bin --edition 2024 --vcs none "$LAB/pulse"
cargo run --offline --manifest-path "$LAB/pulse/Cargo.toml" --bin pulse
```

Cargo manages packages. The manifest names this one and selects its edition, a set of language rules. Its binary target starts at `src/main.rs`. The lockfile records resolved dependencies. Run selects a target, builds it and starts it. Check catches type errors without producing a final binary. Release builds select an optimized profile. Tests run separately. Confirm the generated greeting before editing.

Open [the guided sample](guide/sample.rs) beside the generated file. `use` brings a name into scope. Each `::` steps through the standard library path to the single-precision constant π. The semicolon ends the statement. `fn main()` defines the entry function with no parameters. Braces delimit its body. `println!` is a formatting macro. The exclamation mark identifies a macro invocation. The parentheses enclose its arguments. The quoted format contains one field, with a colon introducing the precision of three digits after the decimal point. The comma separates that format from the expression. `0.25_f32` is a binary32 literal. The suffix fixes its type. The division takes its other operand’s type from π. Parentheses compute the angle before the dot calls its sine method in radians. The star multiplies the result by the gain. Predict the number, then run it.

```bash
cp pilot/guide/sample.rs "$LAB/pulse/src/main.rs"
cargo check --offline --manifest-path "$LAB/pulse/Cargo.toml" --bin pulse
cargo run --offline --manifest-path "$LAB/pulse/Cargo.toml" --bin pulse
cp pilot/starter/sample.rs "$LAB/pulse/src/main.rs"
```

**Task A · sample.** In that starter, import `FRAC_PI_2` from the same module. Print one sine sample at π/2 with quarter gain, using three decimal places. Explain each token, predict the unrounded result and the printed line, then run both commands. A hard-coded answer does not demonstrate the expression.

```bash
cargo run --offline --manifest-path "$LAB/pulse/Cargo.toml" --bin pulse
python3 pilot/run.py sample "$LAB/pulse/src/main.rs"
```

## Entry B · I.04–08 preparation for I.09–10

Read [the guided tone](guide/tone.rs). `mod writer;` loads a sibling helper. A `let` binding gives a value a name. It is immutable unless marked `mut`. The expected parameter types of the helper select an unsigned 32-bit frame count and binary32 amplitude. `for i in 0..frames` visits each index starting at zero and excludes the upper limit. The remainder modulo four is 0–3, so the `as f32` conversion is exact here. Each step advances π/2 at 48 kHz. Predict the frequency and the first four samples.

The supplied [writer](guide/writer.rs) creates a fresh mono signed 16-bit WAV. It refuses an existing file or missing directory. Pass a relative path and 1–48,000 frames to `open`. Each `sample` call appends one value in ±0.5 FS, rounding after scaling by 32,768. `finish` consumes the writer, verifies the count and flushes it. Failure stops this helper with a diagnostic. Revisit receivers at I.13, error handling at I.15 and the helper’s file and byte implementation at I.15 with the WAV reader. This numerical stimulus has abrupt boundaries. Do not use it for playback.

```bash
cp pilot/guide/writer.rs "$LAB/"
cp pilot/starter/tone.rs "$LAB/"
rustc --edition=2024 "$LAB/tone.rs" -o "$LAB/tone"
(cd "$LAB" && ./tone)
```

Here `rustc` compiles one source and `-o` names the program. Parentheses run a subshell. `cd` changes its working directory and `&&` runs the program there only if that worked. The relative path starts with the current directory. Diagnose the failed create operation. Explain why the target directory matters. Create it with `mkdir "$LAB/out"` and rerun the subshell once.

**Task B1 · tone.** Double the original duration and halve the gain without changing rate or frequency. Predict frame count, milliseconds, normalized peak and peak integer. Edit your copy. The checker uses its own fresh directory, exercises the missing directory and verifies every frame.

```bash
python3 pilot/run.py tone "$LAB/tone.rs"
```

**Ownership lab.** In [buffer.rs](guide/buffer.rs), `vec!` constructs a vector owning heap storage. `Vec<f32>` names the vector type with binary32 elements. An index in square brackets reads a position starting at zero. Out-of-range indexing panics. Inside a format field, a name captures the corresponding local variable. The `?` inside a formatting field selects debug output. A binary32 value implements Copy, so reading it by value leaves it initialized. A vector does not. Moving it transfers ownership. The source may be assigned again if mutable. The owner releases storage when dropped. An explicit vector clone allocates separate storage for these elements.

In [the C++ comparison](guide/move.cpp), distinguish binding an rvalue reference from selecting a move constructor. A moved-from vector remains valid with unspecified contents. Guard access by checking its size. Rust rejects reading the moved binding before reinitialization. Predict what each program below does, including whether it prints anything.

```bash
g++ -std=c++17 pilot/guide/move.cpp -o "$LAB/move"
"$LAB/move"
rustc --edition=2024 pilot/guide/moved.rs -o "$LAB/moved"
rustc --explain E0382
```

Read the file, line and column at the arrow. Follow the carets to the rejected use and the earlier move. In [buffer.rs](guide/buffer.rs), `&a` borrows a shared view and `&mut a` borrows exclusive access. Through the latter, `*` accesses the referent. Parenthesize it before indexing. A borrow can end after its final use. While the exclusive access is live, access the buffer through it. Predict the final use of the shared view in [alias.rs](guide/alias.rs). In your own copy move that print before the exclusive borrow. Predict the result and run again.

```bash
rustc --edition=2024 pilot/guide/buffer.rs -o "$LAB/buffer"
"$LAB/buffer"
cp pilot/guide/alias.rs "$LAB/"
rustc --edition=2024 "$LAB/alias.rs" -o "$LAB/alias"
rustc --explain E0502
```

**Borrowing practice.** In [lend.rs](guide/lend.rs) read the parameter as an exclusive borrow of a vector of binary32 samples. A function parameter has a name, colon and type. A caller passes `&mut a`. While the borrow is active only the function can use this access. The parameter binding itself need not be mutable to write through its reference. Indexing follows the reference automatically. The conditional block runs only if the length is positive. Without a return arrow the function returns the empty tuple `()`, called unit. Predict the change and the caller’s subsequent print. After repairing the alias example, run both programs.

```bash
rustc --edition=2024 "$LAB/alias.rs" -o "$LAB/alias"
"$LAB/alias"
rustc --edition=2024 pilot/guide/lend.rs -o "$LAB/lend"
"$LAB/lend"
```

**Task B2 · ownership.** Copy the starter. `pub` makes the function available to the supplied checker. Each parameter gives a name, colon and type. Omitting a return type means there is no result for the caller to use. `.len()` borrows to count the elements. `*=` multiplies in place. Change the parameter so callers lend their original vector exclusively. Accept any length including zero, apply the signed factor once, and leave the same allocation and modified elements available to the caller. No cloning or replacement. Keep the function name and argument order. Explain why making a by-value binding mutable still transfers the vector. Predict which caller operations become legal after return. The checker builds your source as a library and links its own caller. A type error on the starter is intentional.

```bash
cp pilot/starter/ownership.rs "$LAB/"
python3 pilot/run.py ownership "$LAB/ownership.rs"
```

## Entry C · I.11–17 preparation for I.18

A slice is a borrowed window on contiguous elements. `&[f32]` is shared. `&mut [f32]` permits mutation. Borrowing the full vector as a slice lets a processor operate without resizing it. In [iteration.rs](guide/iteration.rs), `struct` groups named fields. The expression with braces supplies each field. A trait specifies behavior. Its method signature ends with a semicolon. `impl Stage for Gain` supplies that behavior for the type. `&mut self` is the exclusive receiver. The dot call borrows the instance for the call. Access fields by name with a dot. The arrow declares the return type. A final expression without a semicolon supplies its value. Here `usize` counts frames, and `self.frames += 1` updates that receiver’s counter by adding one. `as_mut_slice()` lends the entire vector as a writable slice.

Trace the three loops. Shared iteration yields references to samples. Exclusive iteration yields writable references. The final loop takes ownership of the vector and yields values. Predict when the source may be reused, the four printed sample values and the last line reporting the final frame count. In that line the first argument is a format string and the empty braces use the following argument’s default display.

```bash
rustc --edition=2024 pilot/guide/iteration.rs -o "$LAB/iteration"
"$LAB/iteration"
cp pilot/starter/pole.rs "$LAB/"
```

**Task C · pole.** Implement the supplied trait for a one-pole low-pass smoother. On each call move the stored state one quarter of the way toward the input and return the updated state. Start at zero. Keep state per instance and across calls. Before editing, compute the output for +0.5 followed by two zero samples, then −0.5. Trace the receiver’s state before and after each call. Predict a second untouched instance’s response to silence.

```bash
python3 pilot/run.py pole "$LAB/pole.rs"
```

Stop and record any help before opening [the debrief](solutions/README.md). A passing number alone cannot establish readiness.
