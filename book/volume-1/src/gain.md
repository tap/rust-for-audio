<p class="eyebrow">Rust for the Audio DSP Engineer &nbsp; / &nbsp; Volume I &nbsp; / &nbsp; Publishing proof</p>

# Half the level, same buffer

Predict the two peaks before you run this example. Each frame holds one mono sample. In this nine-frame test signal, 1.0 represents full scale. A gain of 0.5 halves each amplitude, a change of about −6.02 dB. The sample rate has no effect on the result.

**Runnable · G1** &nbsp; The function borrows a slice exclusively with `&mut [f32]`. Each `sample` refers to a stored value. The `*` lets the loop change that value in place.

```rust
{{#include ../../../examples/gain/src/main.rs:half_level}}
```

![Input and output amplitudes in full-scale units by frame.](gain.png)

**Peak check.** At frames 2 and 6, input peaks of +1 and −1 FS become +0.5 and −0.5 FS.

**Try it.** In Bash at the repository root, after setup, run the commands below. The first prints the input and output. In `examples/gain/src/main.rs`, change the multiplier to `0.25`. Predict the new peak, rerun both commands, then restore `0.5` to make the regression pass.

```sh
cargo run --locked --offline -p gain
cargo test --locked --offline -p gain
```

<p class="eyebrow next">Ownership &nbsp; / &nbsp; Diagnostic and repair</p>

## Who owns the samples?

The previous example borrowed a buffer. Here, `vec!` creates a vector that owns its storage. Predict what happens when the original name is used after the assignment.

**Compile-fail · G2** &nbsp; Run this fixture from the repository root after building G1.

```rust,compile_fail
{{#include ../../../exercises/ownership/moved.rs:moved}}
```

```sh
rustc --edition=2024 exercises/ownership/moved.rs --out-dir target
```

Look for `E0382` at the final print. Assigning the vector to `next` moves it. Its old binding is uninitialized. The first print can borrow the new owner, but the final print tries to borrow the old binding. The compiler rejects the program before either line prints.

**Repair · G3** &nbsp; Keep both names readable without allocating a second buffer. Make your prediction before comparing the one-character change below.

```rust
{{#include ../../../solutions/ownership/borrowed.rs:borrowed}}
```

```sh
rustc --edition=2024 solutions/ownership/borrowed.rs --out-dir target
./target/borrowed
```

The `&` creates a shared borrow. The original binding still owns the vector, and both prints show `[0.5, -0.5]`. To modify the samples through a borrow, use the exclusive access shown in G1.
