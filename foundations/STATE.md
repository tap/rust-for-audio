# What survives the call?

Continue [I.09–12](BORROWS.md) in the same Bash shell and `$LAB/tone`
directory. Keep `$PACKET`, the manifest, lockfile, `src/writer.rs` and
both I.07 WAV files. Save edits before each replacement of `src/main.rs`.
Use fresh text capture names. Check every edit before running it.

```bash
cargo +1.88.0 check --locked --offline --bin tone
```

Predict the results first. For a compile failure, locate the marked use
and any earlier move, then retry with the smallest repair. Stop on
unexpected errors. Each trace is offline and mono. The sharp edges are
for inspection in numbers only. No playback or audio callback.

## I.13 · Does a block boundary reset the oscillator?

At 48,000 frames/s a 12,000 Hz ramp advances ¼ cycle per frame. Start
at phase zero, sample the phase times 0.5 FS, then advance. `fract()`
keeps the fractional part. Our fixed inputs have positive rate,
nonnegative pitch below the rate and phase in [0, 1). We use exact
binary fractions. No interpolation, lookahead or added latency.

Read [partial.rs](partial.rs) in three passes.

1. A `struct` bundles fields. The tuple structs `Hertz` and `SampleRate`
   each wrap one `f32`, accessible as `.0`. These **newtypes** keep
   pitch and rate distinct at construction. They don't validate
   ranges. The `#[derive(Clone, Copy)]` attribute asks Rust to generate
   those behaviors for these wrappers. Each field supports them. We
   revisit traits at I.18.
2. `Osc` names its fields. An `impl` block defines methods for that
   type. The receiver `&self` reads the instance, `&mut self` borrows
   it exclusively for editing and `self` takes it by value. Rust can
   automatically borrow for a method call. `osc.phase` accesses a
   field and `osc.phase()` calls a method. The two `fill` calls
   temporarily borrow the same oscillator. `mut osc` lets the function
   edit the oscillator it received by value. In `for sample in out`,
   each `sample` is an exclusive reference of type `&mut f32`. We
   unpack iteration at I.17.
3. `vec![0.0; 4]` allocates four zeros. `render` requires a split
   index from 0 through 4. It builds a `Take` with named fields.
   The shorthand `samples,` puts the local vector into the field
   of the same name. `end: osc.phase()` records the final phase.
   `finish(self)` consumes a take and returns its vector. Compare the
   consuming `finish` and mutating `sample` in the I.07 writer.

Predict which print requires the whole `split` value after the vector
has moved. Try this expected failure.

```bash
cp "$PACKET/partial.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0382
```

Consume the separate whole take on the final line. Compare
[phase.rs](phase.rs). A **partial move** leaves untouched fields
available. You cannot move a non-`Copy` field out this way if the
enclosing type implements `Drop`. Its destructor needs the intact
value. C++ can instead leave a moved-from subobject alive with a
type-specific state.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task Q.** Draw phase at the start of each frame. Why do the last
two samples differ between the two renders? Change `render` so the
same state continues into the second slice. Both two plus two and
four plus zero must give identical samples and end phase. Preserve
the caller's starting phase, pitch and rate even for empty slices.

```bash
cargo +1.88.0 run --locked --offline --bin tone > phase.txt && python3 "$PACKET/verify.py" phase < phase.txt
```

## I.14 · Can a late note-off reopen the gate?

[This gate](incomplete.rs) accepts decoded MIDI note numbers from 0
through 127. `u8` can hold 0 through 255, so we rely on these fixed
valid inputs. No byte parsing, velocity or timing conversion. Apply
each event before sampling its specified oscillator phase.

An `enum` has named alternatives called variants. `Wave::Ramp` has no
payload. `Event::On(69)` carries one number. Think of a C++ variant
with named alternatives and a checked pattern syntax. A `match`
expression selects the first matching arm. Each arm pairs a pattern
with a result using `=>`. All possible inputs need coverage.
`Event::Off(note)` destructures the event and binds its number.
`Event::On(_)` ignores that field.

An `if let` tests one pattern and runs its block only on a match.
Here it updates the current key on note-on. The number is copied,
so the subsequent `match` can use the event again. A note-on replaces
any previous key. The gate remembers the last key even when closed.

Which waveform is missing? Try the failure.

```bash
cp "$PACKET/incomplete.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0004
```

Add just the missing arm. Return +0.25 FS below half a cycle and
−0.25 FS from half a cycle onward. Compare [note.rs](note.rs).
Predict the gate state after each event.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task N.** Change the release rule. Only a note-off for the active
key should close the gate. Other releases must preserve the previous
state, including silence. Keep both waveforms and the event sequence.
Would the rule still work for consecutive note-ons on keys 63 and 64?

```bash
cargo +1.88.0 run --locked --offline --bin tone > note.txt && python3 "$PACKET/verify.py" note < note.txt
```

## I.15 · Is the file complete?

Return to the gated file from Task T. Predict its length and peak.
A missing file is recoverable. A panic in the I.07 helper stopped
the run. Here a function reports the outcome to its caller.

- `Option<i16>` has variants `Some(sample)` and `None`. The latter
  represents clean end of the declared frames, distinct from `Some(0)`.
- `Result<T, E>` represents `Ok(value)` or `Err(error)`. The letters
  stand for success and error types. `io::Result<bool>` fixes the
  error type to `std::io::Error`. `use std::io` brings `io` into scope.
  `Ok(())` carries unit. Generic definitions wait until I.19.
- On these results, postfix `?` extracts a success or returns the
  error early from the enclosing function. Here the error type stays
  the same. Compare propagating a C++ error value. There is no
  exception handler to install. `std::error::Error` is a trait for
  describing errors, including possible underlying causes. The
  concrete I/O error also offers `kind()` for branching.

Use the supplied [PCM module](pcm.rs) in place of the old writer
interface. Keep the old file for earlier tasks. The new module accepts
1–48,000 mono 16-bit PCM frames at 48 kHz, with exactly the I.07
header layout. It takes the full range of signed 16-bit counts directly.
I.07 limited floating-point input to ±0.5 FS before conversion.
This module handles only this fixed format.

- `pcm::read` accepts a borrowed text path (`&str`) and returns a
  result containing a vector. In `next`, `io::Result<Option<i16>>`
  separates a complete pair of little-endian bytes, the end of
  declared data and a read error. `while let Some(sample)` repeats
  on a decoded frame. A short header or frame gives `UnexpectedEof`.
  Unsupported headers and trailing data give `InvalidData`.
- `pcm::save` borrows a path and a slice of counts. It creates a
  **new** file, writes the header and counts, then flushes. It
  propagates errors including `AlreadyExists`. A failed write may
  leave a partial new file. Preserve it separately. We defer
  `Read` and `Write` traits to I.18, module visibility to I.24 and
  byte-level checks to I.25.

In [recover.rs](recover.rs), `for sample in &samples` borrows each
count as `&i16`. `unsigned_abs()` returns its magnitude as `u16`,
including 32,768 for −32,768. `max` selects the larger count.
The program first reads your file, then deliberately tries saving to
the same occupied path. Predict which function handles that failure.

```bash
python3 "$PACKET/verify.py" render
cp "$PACKET/pcm.rs" src/pcm.rs
cp "$PACKET/recover.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
cargo +1.88.0 run --locked --offline --bin tone
```

**Task R.** Edit `recover` only. Keep fresh creation and preserve any
existing file. Return `Ok(true)` after a successful save, `Ok(false)`
for `io::ErrorKind::AlreadyExists` and propagate every other error.
A **guard** adds `if condition` between an arm's pattern and `=>`.
A false guard lets matching continue. How would a missing parent
directory differ from a collision?

```bash
cargo +1.88.0 run --locked --offline --bin tone > recover.txt && python3 "$PACKET/verify.py" recover < recover.txt
python3 "$PACKET/verify.py" render
```

## I.16 · Who owns the envelope counter?

Trace the loop in [twice.rs](twice.rs). A **closure** is a callable
value that can capture its surroundings. Vertical bars delimit parameters.
`|x: f32|` introduces one input, `||` none. The expression or block
that follows supplies the body. The call syntax resembles a function.
Rust infers the capture mode from use unless you specify `move`.

- `scale` reads `gain` by shared borrow. As with a C++ lambda, the
  lifetime of borrowed data matters. Rust checks those borrows.
- `inspect` takes ownership of the vector through `move` and reads
  only its length. `deliver` also takes ownership but moves its vector
  **out** on return. Which can be called twice?

```bash
cp "$PACKET/twice.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0382
```

Remove just the second delivery. Compare [envelope.rs](envelope.rs).
Predict the two buffers at constant half gain and the counter after
the split call sequence.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

Preview the callable traits. `FnOnce` permits a consuming call.
`FnMut` also allows calls through exclusive access. `Fn` adds calls
through shared access. `deliver` supports only `FnOnce`. Both
`inspect` and `scale` support all three. See I.18–19 for traits
and bounds.

**Task E.** In `process`, keep `scale`. Add a second closure with a
`let mut` binding for repeated calls. Take one sample by value. Use
`(*count).is_multiple_of(2)` before incrementing to choose total
linear gain ¼ on even frames and ½ on odd frames. Advance the
counter exactly once inside the closure and use the returned value
in the loop. Keep both calls sharing the same frame sequence.
The closure needs exclusive access to update through `count`.
An empty block consumes no frames. Use only these small counts so
the increment fits. When can the caller read the count again?

```bash
cargo +1.88.0 run --locked --offline --bin tone > envelope.txt && python3 "$PACKET/verify.py" envelope < envelope.txt
```

The terminal checks compare only the displayed traces and the I.07
render. Compare your code and explanations with the
[worked answers](answers/STATE.md). Keep the package for [I.17–20](STAGES.md),
where we examine the loop bindings and reuse of the source vector.

[Methods](https://doc.rust-lang.org/1.88.0/reference/items/associated-items.html#methods)
· [Destructors](https://doc.rust-lang.org/1.88.0/reference/destructors.html)
· [Patterns](https://doc.rust-lang.org/1.88.0/reference/patterns.html)
· [Matching](https://doc.rust-lang.org/1.88.0/reference/expressions/match-expr.html)
· [I/O errors](https://doc.rust-lang.org/1.88.0/std/io/struct.Error.html)
· [Fresh files](https://doc.rust-lang.org/1.88.0/std/fs/struct.File.html#method.create_new)
· [Options](https://doc.rust-lang.org/1.88.0/std/option/)
· [Results and error propagation](https://doc.rust-lang.org/1.88.0/std/result/)
· [Error trait](https://doc.rust-lang.org/1.88.0/std/error/trait.Error.html)
· [Closure captures](https://doc.rust-lang.org/1.88.0/reference/types/closure.html)
