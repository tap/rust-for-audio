# Can one loop drive different stages?

Continue [I.13–16](STATE.md) in the same Bash shell in `$LAB/tone`.
Keep `$PACKET`, the package, both helper modules and the WAV files.
Work offline on the short, finite mono signals below. We measure levels
in full-scale units (FS). No playback, device or real-time claim.

Before each copy, save your edits. Use fresh names for text captures.
Each section starts with one expected compiler error. Predict its
location before you check. Read the explanation and compare your
repair to the linked starter. After **every edit**, check again before
running. Stop on unexpected errors.

```bash
cargo +1.88.0 check --locked --offline --bin tone
```

## I.17 · When does a meter read its samples?

Start with the peak loop in [consumed.rs](consumed.rs). A `for` loop
uses `IntoIterator` to obtain an iterator from its input. The `Iterator`
method `next` yields `Some(item)` or `None`. The loop binds
the item and runs the body, stopping at the first `None`. Think of a
C++ input range with a cursor that can advance and report exhaustion
in one call. Rust checks the borrow or move used to obtain that cursor.

For a vector of `f32`, predict when you can edit the vector again.
`Item` names the type of one yielded value. We'll explain its declaration
at I.20.

| Expression | Item | Effect on the vector |
|---|---|---|
| `audio.iter()` | `&f32` | Shared access. Wait for the last uses of the borrow, including retained references, before editing. |
| `audio.iter_mut()` | `&mut f32` | Exclusive access. Edit through the yielded references. |
| `audio.into_iter()` | `f32` | Moves the vector into its iterator. The original binding loses the value even if you take no items. |

In `meter` the input is already a shared slice. The loop borrows
each sample. Its `abs` method works on a copied float. Compare the
RMS calculation to a loop that accumulates each squared sample.

- `map` builds a lazy adapter. Each request pulls an item and calls
  the closure. In `*x * *x` the middle star multiplies the two
  dereferenced values. `sum` drives this adapter. The annotation
  on `energy` selects a float result. Divide by length and take
  the square root. The empty-input convention is zero for both readings.
- In `center`, `sum` also accepts shared float references directly.
  Which borrow ends before the editing loop starts? On a nonempty
  block, `-=` subtracts the mean and writes the result back through
  the exclusive reference. Changing block boundaries can change this
  DC removal. It has no streaming filter state.
- In `main`, `_pending` names an intentionally unused adapter.
  Predict the visit count when nothing requests an item.
  `collect` drives a different adapter to build a vector of opposite
  polarity. Its destination type comes from the binding. `zip` pairs
  elements up to the shorter length. Here the lengths match by construction.
  `|(a, b)|` unpacks each pair of owned floats. Mix with equal weights.

Which vector read is too late?

```bash
cp "$PACKET/consumed.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0382
```

Save the length before building the mix. Compare [meter.rs](meter.rs).
Predict peak and RMS for [0.5, −0.5] and [−0.5, 0.25]. Calculate the
DC-free result for [0.5, 0.25].

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task M.** Make the adapter that counts visits produce `inverse`
itself. Eliminate the second inversion pass. Preserve the prints,
including the visit count before either meter. Require one visit per
source frame and silence on both mixed frames. How could a meter
computing mean absolute magnitude fool the symmetric test?

```bash
cargo +1.88.0 run --locked --offline --bin tone > meter.txt &&
    python3 "$PACKET/verify.py" meter < meter.txt
```

## I.18 · What should a stage remember?

In [missing.rs](missing.rs), `trait Stage` declares shared behavior.
Its `tick` declaration ends with a semicolon. Each implementation
must supply that method. The body of `clear` supplies a default.
`impl Stage for Gain` associates that behavior with our tuple struct.
This names an explicit contract. Having a method of the right shape
alone does not implement it. Unlike a C++ base class, the trait adds
no base subobject. Both block functions know the concrete stage type.

Revisit [pcm.rs](pcm.rs). A file implements both
[Read](https://doc.rust-lang.org/1.88.0/std/io/trait.Read.html)
and [Write](https://doc.rust-lang.org/1.88.0/std/io/trait.Write.html).
The `use` declaration brings the traits into scope so you can call
their methods on the file. The provided methods `read_exact` and
`write_all` handle short transfers, filling the requested buffer
or writing all its bytes on success. Both can report errors.

`#[derive(Default)]` generates a different trait implementation,
constructing a pole with each field's default. `Pole::default()`
starts `y` at zero here. Likewise I.13's `Clone` and `Copy` derives
requested implementations for copying the wrappers. Deriving
`Default` gives the pole no reset behavior after construction.

```bash
cp "$PACKET/missing.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0046
```

Implement `tick` for `Gain` by multiplying the input by its field.
Match the receiver in the trait. Compare [stage.rs](stage.rs).

Each input frame produces one output immediately. After gain, apply
a one-pole filter with coefficient ¼. Move `y` one quarter of the
remaining distance toward the current sample, then return the **new**
state. The three-element array is copyable. Predict both array traces
and each pole's next silent output. Check whether the split changes
the result.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task C.** Override `clear` for the pole alone. The first output
after clearing must agree with a fresh pole on the same input.
Clear twice with the same effect. Keep the other pole's history
and the gain setting intact.

```bash
cargo +1.88.0 run --locked --offline --bin tone > stage.txt &&
    python3 "$PACKET/verify.py" stage < stage.txt
```

## I.19 · Can we share the runner?

The two block functions differ only in stage type. In
[unbound.rs](unbound.rs), `fn run<S>` introduces a type parameter.
The compiler infers `S` from the stage we borrow. What operations
may the function rely on for every such type?

A **bound** states a requirement. For example, `A: Stage` requires
a type implementing `Stage`. Read `chain` as a function with two
independent type parameters. It can call `run` with either stage.
The syntax `where S: Stage,` between a parameter list and the body
expresses the same requirement as writing `S: Stage` between angle
brackets. The final comma is optional. This snapshot requires only
`tick` and keeps all state between calls.

```bash
cp "$PACKET/unbound.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0599
```

Give `run` the bound using `where`. Compare [runner.rs](runner.rs).
Rust checks the generic body against its declared requirements.
A C++ template can defer checking a dependent method call until
instantiation. For these concrete Rust calls, **monomorphization**
specializes generic code for the types used. The optimizer can
inline or merge code. We make no prediction about the binary size.

The starter uses `let _ = second;` to explicitly ignore one argument.
Predict the output and final pole state.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task H.** Replace the body of `chain` with two calls to `run`.
Apply the first stage to the entire supplied block, then the second
to that result, once each. Keep the same instances across the split,
with no reset or work per sample on empty input. Why might swapping
the two stages leave these three outputs unchanged? Compare state too.

```bash
cargo +1.88.0 run --locked --offline --bin tone > runner.txt &&
    python3 "$PACKET/verify.py" runner < runner.txt
```

## I.20 · Can a sample become a decision?

Return to I.17's consuming map and collection. In
[mismatch.rs](mismatch.rs) the helper `route` generalizes that loop.
Our `Port` trait declares two **associated types**. Each implementation
specifies its own `Input` and `Output`. Within the trait, `Self`
stands for the implementing type. Compare `Self::Input`, a type,
with `self`, a receiver binding. Outside the trait, the bound
`P: Port` lets us name `P::Output`. Think of a C++ nested type alias
that each implementation is required to supply.

- `struct Level;` introduces a type without fields and a value of
  that name. `&mut Level` borrows a temporary instance. This port
  turns each signed sample into a magnitude.
- `Over` produces one `bool` decision per input. The destination
  vector type follows from the selected port. The closure borrows
  the port exclusively to call `tick` once per item.
- `I: IntoIterator<Item = P::Input>` requires the source to yield
  exactly the port's declared input type. Here `=` specifies type
  equality. The caller chooses the source and port types together.
  An iterator itself also implements `IntoIterator`.

What does the shared iterator supply to `Level`? Does the fact that
a float is copyable change the iterator's item type?

```bash
cp "$PACKET/mismatch.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0271
```

Pass the vector by value for consuming iteration. Compare
[port.rs](port.rs). Predict the flags at threshold 0.25 FS.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task D.** Keep the two routes and the generic helper. Change
`Over` itself to accept either polarity, returning true only when
the magnitude **exceeds** its nonnegative threshold. Check the exact
boundary and try routing signed input directly. What flags should
−0.5, −0.375 and 0.5 FS produce at 0.375 FS?

```bash
cargo +1.88.0 run --locked --offline --bin tone > port.txt &&
    python3 "$PACKET/verify.py" port < port.txt
```

The terminal checkers compare the displayed traces on Rust 1.88.0.
Compare reasoning and code with the [worked answers](answers/STAGES.md).
Before [I.21–23](EFFECTS.md), explain which functions preserve state across blocks,
which allocate a fresh vector and which require a particular item type.

[Iteration](https://doc.rust-lang.org/1.88.0/std/iter/)
· [Vector iteration](https://doc.rust-lang.org/1.88.0/std/vec/struct.Vec.html#method.into_iter)
· [Traits](https://doc.rust-lang.org/1.88.0/reference/items/traits.html)
· [Default](https://doc.rust-lang.org/1.88.0/std/default/trait.Default.html)
· [Bounds](https://doc.rust-lang.org/1.88.0/reference/trait-bounds.html)
· [Monomorphization](https://doc.rust-lang.org/book/ch10-01-syntax.html#performance-of-code-using-generics)
· [Associated types](https://doc.rust-lang.org/1.88.0/reference/items/associated-items.html#associated-types)
· [IntoIterator](https://doc.rust-lang.org/1.88.0/std/iter/trait.IntoIterator.html)
