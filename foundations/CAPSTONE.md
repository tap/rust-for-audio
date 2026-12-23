# Glass Harbor

Continue [I.24–25](LIBRARY.md) in the same Bash session in `$LAB/tone`.
Keep the corrected workspace, its lockfile, library and tests, the
`out` directory and `$PACKET`. Save your earlier edits outside the
project. We will replace `src/main.rs` and add two modules. Check that
`out/harbor.wav` and `out/variation.wav` are unused names.

## I.26 · Can you hear the history of a chord?

What should you hear in the half second after the players stop? In
*Glass Harbor*, the final note gets one softer reply. If you reset the
delay at the end of the score, you cut off the tail of that reply. If you feed the
reply back into the delay, the instrument keeps answering itself.

Build a 19.8-second mono synthesizer at 48 kHz. First predict the signal
at two instants. Then finish the mix, render a file and change the
cadence. Playback is optional. Start at low monitor gain if you listen.

### Read the score as events

Open [score.rs](harbor/score.rs). The nested array has eight rows of
nine MIDI keys. Each row gives a bass note, three sustained parts and
five successive melody notes. Each entry becomes a `Note` with an
onset, length, key, level and two envelope times. Unlike the gate in
I.14, every note here has a known end. Its half-open range of frames
specifies the whole event. The score schedules 72 notes in all.

| Bar | Bass | Three sustained keys | Melody keys |
|---|---|---|---|
| 1 | D2 | A3 C♯4 F♯4 | A4 E5 C♯5 A4 F♯4 |
| 2 | C♯2 | A3 E4 A4 | B4 C♯5 E5 C♯5 A4 |
| 3 | B2 | A3 D4 F♯4 | F♯4 C♯5 D5 F♯5 E5 |
| 4 | G2 | G3 B3 F♯4 | D5 B4 A4 F♯4 D4 |
| 5 | E2 | G3 B3 D4 | G4 B4 D5 E5 F♯5 |
| 6 | F♯2 | A3 C♯4 E4 | C♯5 A4 E5 C♯5 A4 |
| 7 | G2 | B3 D4 F♯4 | B4 D5 F♯5 A5 E5 |
| 8 | D2 | A3 B3 F♯4 | A4 E5 C♯5 A4 D5 |

At 100 quarter notes per minute, one beat lasts 28,800 frames. A bar
of four beats lasts 115,200. The melody uses sixteenth-note boundaries
7,200 frames apart. Read the first rhythm array as boundaries, including
the end of the last note. For instance, the second melody note starts
at step 2 and ends just before step 5. The second bar shifts those
boundaries. Predict which note first moves relative to the pulse.

In `Note::add`, the index `i` starts again at zero for each voice.
`span` borrows just that event's part of the shared bus. Multiplication
by the envelope precedes addition to the mix. Each exclusive borrow
ends before the next event is mixed, even for overlapping notes.
In C++ you might pass overlapping spans to separate functions. Here
sequential calls keep the mutable loans separate in time.

### Trace the oscillator and the envelopes

The table stores one octave in millihertz, rounded from equal temperament
with A4 at 440 Hz. Octave scaling uses integer arithmetic, so division
can lose a fraction of a millihertz. For a rate of 48,000 samples per
second, a full turn is 48,000,000 phase units. A4 advances 440,000 per
sample. The remainder operator wraps the integer product before the
conversion to `f32`. This bounded score fits `u64`. An indefinitely
running sample counter would need a different overflow contract.

`fract()` takes the fractional part. The triangle starts at zero,
reaches +1 at a quarter turn and −1 at three quarters. Multiplying it
by two minus its magnitude rounds its corners. Try those three inputs
by hand. The voice adds a quieter octave at twice the phase. This is a
simple periodic waveform with harmonics. It makes no band-limiting
guarantee.

Each envelope takes the smallest of the rising ramp, the falling ramp
and one. Both endpoints are zero. The bass takes 20 ms to rise, the
sustained parts 120 ms and the melody 5 ms. The last two melody events
meet without an overlap. Sum the largest simultaneous levels. The bass
contributes at most 0.1 FS, the three sustained parts together 0.135 FS
and the melody 0.112 FS. Why can you use one melody level even though
there are five melody notes per bar?

### Connect the stages

Read [main.rs](harbor/main.rs). There is one filter and one delay for
the whole piece. The shared filter moves one quarter of the remaining
distance toward the current bus sample. That convex combination cannot
increase the bound above 0.347 FS. A single echo at three eighths of the
filtered level gives a conservative bound below 0.478 FS. This leaves
room under our 0.5 FS output limit.

A dotted eighth lasts three quarters of a beat. The delay therefore
holds 21,600 frames. The braces around `score::ECHO` in the generic
argument tell Rust to use a constant expression. The delay reads its
oldest sample before storing the new one. Its output stays zero for
the first 21,600 frames. The current filtered path has no such wait.

**Predict.** Inject 0.5 at frame zero into otherwise silent input.
What should the filter produce at frames 0 and 1? What should the
output be at frames 21,600 and 21,601? Does an impulse in the last
frame of a bar change the first frame of the next bar?

Copy the three files, then run all eight binary tests. Expect two
assertion failures.

```bash
cp "$PACKET/harbor/main.rs" src/main.rs
cp "$PACKET/harbor/score.rs" src/score.rs
cp "$PACKET/harbor/output.rs" src/output.rs
cargo +1.88.0 check --frozen --bin tone
cargo +1.88.0 test --frozen --bin tone
```

**Task Y.** In `mix` keep the current filtered signal at unity and
add one delayed copy at three eighths of its signed value. Change only
that function. Leave the samples entering the delay untouched. Explain
the failed `echo_arrives_once` and `carry_state_over_bar_lines` tests
before checking the repair.

### Write and measure the piece

[output.rs](harbor/output.rs) specializes the I.15 file contract for
this larger render. Leave the earlier one-second reader alone. After
eight bars, feed one beat of zeros (28,800 frames) through the filter
and delay. Stop at 950,400 frames and discard any remaining state.
Processing that many frames at once and keeping the resulting vector
are deliberate offline choices.

Why stop by frame count? In `silent_pcm_can_hide_pole_state`, a
+½ impulse followed by 28,800 zeros leaves zero PCM counts. Yet
[`to_bits`](https://doc.rust-lang.org/1.88.0/std/primitive.f32.html#method.to_bits)
reads the pole sample's binary32 representation as the integer 2.
With gradual underflow each unit here is 2⁻¹⁴⁹ FS. At two units,
the next correction is −½ unit. Rounding to nearest with ties to
even gives negative zero, leaving the state unchanged. A loop waiting
for exact zero in the filter could run forever.

The helper checks every sample before opening a new file. Scaling by
32,768 and calling `round()` makes half-count ties go away from zero.
The file has a 44-byte header followed by little-endian signed 16-bit
counts. `BufWriter` collects small writes. Calling `flush` explicitly
lets the program report errors. A failed write may leave a partial
file. Keep that file separately before retrying. Here `main` returns
`std::io::Result<()>` so a propagated I/O error gives a failing exit
status. The tests marked `#[should_panic]` expect the internal range
checks to stop invalid inputs.

```bash
cargo +1.88.0 fmt --all -- --check
cargo +1.88.0 clippy --workspace --all-targets --frozen -- -D warnings
cargo +1.88.0 test --workspace --frozen
cargo +1.88.0 test --workspace --frozen --release
cargo +1.88.0 run --bin tone --frozen --release
python3 "$PACKET/harbor_check.py" out/harbor.wav
```

Expect the eight binary tests, library tests and doc example to pass.
The [checker](harbor_check.py) expects 950,400 frames with a peak
magnitude of 11,136 counts. The final 100 ms must be digital silence.
The exact digest covers all file bytes on the pinned Linux setup. If
the duration and peak match but the digest differs, inspect the score,
phase arithmetic, event order and rounding before trusting the result.

### Change the cadence

**Task Z.** Keep the first seven bars intact. In bar eight change just
the last melody key from D5 to A4. Keep the attack, level, onset and
duration. Save to `out/variation.wav` by changing the output path in
`main`. Preserve the original file. Compute the onset from the bar
number and the second rhythm array. Is that necessarily the first
different stored sample?

```bash
cargo +1.88.0 check --frozen --bin tone
cargo +1.88.0 test --workspace --frozen
cargo +1.88.0 run --bin tone --frozen --release
python3 "$PACKET/harbor_check.py" out/harbor.wav out/variation.wav
```

Compare both endings and your predictions with the
[worked answers](answers/CAPSTONE.md). Before Volume II, explain which
objects own the audio, when each borrow ends and why one delay must
survive all eight bars. Identify the allocations, file operations and
unbounded waiting that would be unsuitable for an audio callback.

[Const arguments](https://doc.rust-lang.org/1.88.0/reference/items/generics.html#const-generics)
· [Rounding](https://doc.rust-lang.org/1.88.0/std/primitive.f32.html#method.round)
· [Buffered output](https://doc.rust-lang.org/1.88.0/std/io/struct.BufWriter.html)
· [Returning from main](https://doc.rust-lang.org/1.88.0/std/process/trait.Termination.html)
