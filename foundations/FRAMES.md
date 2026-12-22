# From a gain reading to a sample buffer

Continue [I.01–04](README.md) in the **same** `tone` directory, Bash
session and Rust 1.88.0 toolchain. Use your working I.04 project. Check
that `pwd` ends in `/tone` and `echo "$PACKET"` points to this packet.
Keep your manifest and lockfile. Each copy to `src/main.rs` replaces the entry point.
At I.07 also add `src/writer.rs`.
Save your working edits separately before moving on. Stop on unexpected
errors. Keep the answers closed until you have recorded your predictions.

## I.05 · Which numbers fit?

The wet sample from Task G has an amplitude in full-scale units.
Can its pulse-code modulation (PCM) **count** fit in 16 signed bits?
Inspect [units.rs](units.rs). Each `{}` formats the next argument.
A name inside braces, such as `{frames}`, reads a local binding directly.
The underscore in `32_767` separates digits for readability.

| Quantity | Representation and convention |
|---|---|
| Mono dry and wet | `f32` binary32. Multiply by 32,768 to express the level in counts. This still produces a float. Both examples land on exact integers. |
| Frame count | `usize`, an unsigned integer with the platform's pointer width. One frame contains one sample here. |
| Integer boundary test | Signed `i32` input and signed `i16` destination, with 32 and 16 bits respectively. |

First inspect `i16::try_from(count).is_ok()`. Use this supplied expression
as a range probe. It returns a Boolean, `true` if the integer conversion
succeeds and `false` on failure. We unpack the result at I.14–15.
Now compare `count as i16`. This narrowing **integer** cast keeps the low
16 bits and interprets them as signed. It has no failure indicator.
Neither operation specifies how to round fractional samples.

Use `f64` binary64 for the independent MIDI calculation. The suffix on
`note` fixes the note type. `powf` raises its receiver to a floating
exponent. Predict both PCM values, the conversion result and the frequency
using A4 = 440 Hz and twelve equal steps per octave.

```bash
cp "$PACKET/units.rs" src/main.rs
cargo +1.88.0 run --locked --offline --bin tone
```

**Task U.** Increase the integer input by one and the note by one octave
to 81. Keep the reference note 69 in the exponent. Explain any sign change.
A failed checked conversion here is an expected data result.

```bash
cargo +1.88.0 run --locked --offline --bin tone > units.txt && python3 "$PACKET/verify.py" units < units.txt
```

## I.06 · Where does the return value go?

Try a separate stateless waveshaper on one positive sample. In
[semicolon.rs](semicolon.rs), the parameter `x: f32` takes one value.
The arrow declares the return type. Rust lets the last expression
in braces supply the value. A trailing semicolon turns that expression
into a statement and leaves the block with the unit value `()`.
That cannot satisfy an `f32` return. In C++ you would typically write
an explicit return statement here. Rust also supports explicit returns.

Predict ½x − x³ at +0.5 FS. Will the program reach the print?

```bash
cp "$PACKET/semicolon.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0308
```

Expect a type mismatch. Find the marked return type. Remove only the
semicolon after the cubic expression. Compare with [shape.rs](shape.rs)
and check the positive sample.

```bash
cargo +1.88.0 check --locked --offline --bin tone
cargo +1.88.0 run --locked --offline --bin tone
```

**Task W.** Pass −0.5 instead. Leave the function and format unchanged.
Explain why the sign should reverse.

```bash
cargo +1.88.0 run --locked --offline --bin tone > shape.txt && python3 "$PACKET/verify.py" shape < shape.txt
```

## I.07 · Can we verify the file without listening?

Bypass the waveshaper. [render.rs](render.rs) makes two mono 48 kHz
WAV files, each starting at phase zero. These are short diagnostic
signals with sharp edges. Use numeric checks only.

`mod writer;` introduces the [supplied sibling file](../pilot/guide/writer.rs).
Revisit modules at I.24. Read its interface before using it.

- `writer::open` takes a path and 1–48,000 frames as an unsigned
  32-bit integer. The quoted paths refer to text stored in the program.
  The file must be new. Use an existing parent directory.
- Each `sample` call temporarily borrows the writer exclusively and
  advances it by one frame. Supply one finite `f32` in ±0.5 FS.
  It scales by 32,768 and rounds to the nearest integer, ties away from
  zero. `finish` consumes the writer, checks the count and flushes it.
  Revisit ownership, borrowing and method receivers at I.09–10 and I.13.
- On failure this helper stops the program with a panic. Keep any partial
  files separate. Replace the error handling at I.15.

`render` takes a `bool` and returns unit by default. An `if` expression
selects the path using one of two blocks. `for i in 0..frames` binds
successive integers starting at zero and **excluding** the upper bound.
Remainder `%` reduces each position to 0–3 before the exact conversion
to `f32`. A quarter turn per frame produces a four-frame period.

The second pass adds a minimal envelope. The condition asks whether
gating is enabled **and** the current index equals zero **or** is the last
index, grouped as in the parentheses. Rust uses `==` for equality,
`&&` for logical AND and `||` for logical OR. These logical operators
skip the right operand when the left already determines the result.

Predict duration, frequency and peak count at 480 frames and gain 0.125.
With no `out` directory yet, first predict which operation will fail.

```bash
cp "$PACKET/../pilot/guide/writer.rs" src/writer.rs
cp "$PACKET/render.rs" src/main.rs
cargo +1.88.0 run --locked --offline --bin tone
```

Expect a fresh-file creation error. Create the missing directory with
`mkdir`, retry and rename the resulting directory with `mv` to preserve
it. Use fresh names. Stop if either destination already exists.

```bash
mkdir out
cargo +1.88.0 run --locked --offline --bin tone
mv out first-render
mkdir out
```

**Task T.** Double the duration and halve the linear gain for both
passes. Preserve the phase increment and all interior frames between
passes. Predict the new cycle in counts and the end of the gated file.

```bash
cargo +1.88.0 run --locked --offline --bin tone && python3 "$PACKET/verify.py" render
```

The checker reads `out/tone.wav` and `out/gate.wav`. If you need another
attempt, rename `out` to a new unused name and recreate it first.

## I.08 · Which indices contain samples?

Keep the writer file. The next entry point leaves it unused and renders
the ideal quarter-cycle values in memory. Read [past_end.rs](past_end.rs).

- Brackets enclose an array of four `f32` samples. Access by zero-based
  index. `Vec<f32>` names a growable owned buffer of the same element
  type. We study type parameters at I.19. Like a C++ vector it may
  allocate. Rust indexing checks bounds even in release builds.
- `Vec::with_capacity(8)` starts empty with room for at least eight
  elements. `len()` reports the current length. `push` adds one sample.
  A `while` loop tests its condition before every iteration.
- The tuple `peak` pairs magnitude and position. The fields are `.0`
  and `.1`. A `loop` repeats until `break` exits it. `+= 1` increments
  the index. Update the tuple only for a strictly larger absolute value.

Predict the first peak position and the last valid index after four
pushes. Why does the following loop take one step too many?

```bash
cp "$PACKET/past_end.rs" src/main.rs
cargo +1.88.0 run --locked --offline --bin tone
```

Expect an index panic. Stop when the index **equals** the length.
Compare [buffer.rs](buffer.rs) and rerun.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task B.** Change the requested frame count to five. Keep the array,
capacity and first-peak rule. Predict all five values and peak position.

```bash
cargo +1.88.0 run --locked --offline --bin tone > buffer.txt && python3 "$PACKET/verify.py" buffer < buffer.txt
```

The output checks cover these inputs only. Explain how your gate would
handle a nonzero first sample and how your peak search would handle a
larger negative sample. Which value repeats? Where does the fifth sample live? Keep the vector
for I.09 and compare your reasoning with the [worked answers](answers/FRAMES.md).

[Checked conversions](https://doc.rust-lang.org/1.88.0/std/convert/trait.TryFrom.html)
· [Cast rules](https://doc.rust-lang.org/1.88.0/reference/expressions/operator-expr.html#numeric-cast)
· [Block values](https://doc.rust-lang.org/1.88.0/reference/expressions/block-expr.html)
· [Loops](https://doc.rust-lang.org/1.88.0/reference/expressions/loop-expr.html)
· [Vector guarantees](https://doc.rust-lang.org/1.88.0/std/vec/struct.Vec.html#guarantees)

Continue to [I.09–12](BORROWS.md) in the same project.
