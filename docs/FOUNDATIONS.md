# From one sample to a stateful stage

**Instructor plan for I.01–18 · R1, R2 and R6.** Can a C++ DSP engineer
new to Rust explain where each sample lives, who can change it and what
survives the next call? Keep one offline binary called `tone`. Start with
a terminal value. End with two independent filter histories. No device,
editor, C++ library or native compiler experiment is a prerequisite.

The [Volume I reader](../README.md#read-the-current-rust-lessons)
continues beyond this instructor plan through I.26. See the
[extension](CURRICULUM.md#first-use-map) for the handoff to the offline
synthesizer and the [replay record](../foundations/REPLAY.md) for coverage.

This plan turns the [first use map](CURRICULUM.md#first-use-map) into
handoffs between lessons. Each row depends on the preceding row. Use the
lesson ID plus **P** for a reasoned prediction, **M** for a change to the
working project and **T** for a transfer to a different input or failure.
Keep the checks below in the instructor copy until the attempt. They are
design targets, not observed learner results.

## Keep the same project

- Start with a fresh directory outside this repository. Use the
  [setup companion](PILOT_SETUP.md) for prerequisites. The reference
  target is x86-64 Linux, Bash, Rust 1.88.0 with edition 2024. Prepare
  tools online first. Use only the standard library for this sequence.
- Keep the package created at I.01, its `src/main.rs` and the lockfile
  generated at I.02. Use `cargo +1.88.0` in the package directory
  outside the pinned checkout. Check the named binary after each edit,
  then run it offline. Preserve the last working source separately
  before each failure exercise. Collect the prediction, actual result,
  cause and minimal correction. Diagnose a compiler failure using the
  primary span, the relevant uses and the error explanation when available.
- At I.07 add a supplied writer beside the entry point. Introduce its
  interface before use. Fresh files live under `out/` in the package
  root. At I.15 teach and replace the error path. Keep earlier metrics
  as regression checks. Never overwrite an existing learner file.
- Use original numerical stimuli only. Full scale (FS) is 1.0 in
  magnitude. I.03–04 have no clock. Use mono binary32 samples at
  48,000 frames/s for timed examples except where stated. No playback. The short diagnostic sequences have sharp edges.

## I.01–06 · What number will the program print?

| ID | P and M in the same project | T and instructor check |
|---|---|---|
| I.01 | Predict which compiler the shell selects. Create the edition 2024 binary, locate its entry file and predict the greeting without editing the entry point. | Diagnose a missing tool from a supplied failed command. Check the search path and the selected version in a fresh shell before retrying. |
| I.02 | Generate the lockfile, inspect it and the manifest, then run the greeting unchanged. Compare check, build, run and test. Revisit release at I.04. | Select a nonexistent binary and correct the target name. Distinguish a successful test command reporting zero tests from a checked sample. Keep test internals supplied until I.25. |
| I.03 | Trace the import path, entry point, expression, suffix, method call, formatting macro and precision. Evaluate a quarter-cycle sine at quarter gain. | Task S doubles only the peak multiplier. Expect 0.250000 then 0.500000. Changing only the text must fail review. |
| I.04 | Restore the 0.25 peak in the same entry file. Diagnose the reassignment failure and make the outer gain mutable. Explain why the repaired probe and wet levels are −0.125 and +0.125 at outer gain 0.5. | Task G uses outer gain 0.25 and inner gain −0.125. Expect dry 0.250000, probe −0.031250 and wet 0.062500 in development and release. Show that the probe leaves the outer gain intact. |
| I.05 | Label sample, PCM count, frame count and frequency with units and types. Scale the I.04 dry and wet levels by 32,768 to 8,192 and 2,048 counts. Use a supplied checked integer conversion and success indicator before introducing a narrowing cast. | Compare 32,767 and 32,768 as signed 32-bit inputs to a signed 16-bit destination. Require acceptance then rejection. A narrowing integer cast of the latter gives −32,768. Separately use binary64 for MIDI note 69 at 440 Hz and note 81 at 880 Hz. |
| I.06 | Extract a binary32 waveshaper returning half the input minus the input cubed. Predict its value at 0.5. Explain the tail expression and unit. | Terminate the tail expression with a semicolon. Require a return-type failure at the intended function, then restore the value. Verify +0.125 at +0.5 and −0.125 at −0.5. |

I.05 separates an integer range check from signal quantization. Supply
the result inspector until I.14–15. Teach the [integer cast rules](https://doc.rust-lang.org/1.88.0/reference/expressions/operator-expr.html#numeric-cast)
and [checked conversion](https://doc.rust-lang.org/1.88.0/std/convert/trait.TryFrom.html)
without requiring the reader to implement a trait. Evaluate the waveshaper
as a separate test signal. Leave it bypassed for the tone check.

## I.07–12 · Who owns the frames?

| ID | P and M in the same project | T and instructor check |
|---|---|---|
| I.07 | Introduce conditions, loop exit, while, half-open ranges and the loop binding. Stream one sample per frame into the supplied writer. Use a quarter-cycle phase increment and 0.125 gain for 480 frames. | Recover from a missing output directory. Double duration and halve gain. Expect 12 kHz, 960 frames, 20 ms and 2,048 peak PCM counts. In a separate envelope pass force the first and last frame to zero and check the unchanged interior. |
| I.08 | Use a tuple for peak and position, a four-sample array for one cycle and an owned vector for the render. Predict length and the last valid index. | Render a five-frame prefix. Expect a full cycle followed by its first sample. Demonstrate an out-of-bounds access in isolation and correct the loop bound. Distinguish capacity from length. |
| I.09 | Copy one sample and move the vector by value. Predict which reads remain valid, then reinitialize the mutable source. | Compare a deep clone by changing just its first element. In C++ distinguish the rvalue cast from the selected operation. Guard access to a moved-from vector by its size. Rust rejects the moved read before reassignment. |
| I.10 | Teach shared and exclusive references, dereferencing and a short reborrow. Apply half gain through an exclusive vector parameter. Check the caller’s original values after return. | Keep a shared view live across an exclusive edit. Require the conflict to involve those uses. Shorten the overlap and retry. Input [0.5, −0.25] must become [0.25, −0.125] in place. Include an empty vector. |
| I.11 | Borrow slices. Interleave left [0.5, 0.25] and right [−0.25, −0.5] as two stereo frames, then lay them out as two contiguous planes. | Split the planar storage at index two and silence only the right plane. A split at the same index in interleaved storage separates frames. Reject an odd sample count before pairing. |
| I.12 | Return the first frame borrowed from a nonempty, validated interleaved block. Explain the single input lifetime, then tie a selected view to the correct input among two borrows. | Try returning a slice of local scratch storage. Require a lifetime diagnostic. Repair by borrowing caller storage. An annotation cannot keep the scratch allocation alive. |

Use the [pilot writer](../pilot/guide/writer.rs) as the supplied contract
for I.07. Introduce the sibling module declaration locally. The helper
accepts 1–48,000 frames, finite samples within ±0.5 FS and a fresh path.
It rounds after scaling by 32,768 and stops on failure. Explain borrowing
for each sample and final consumption for the finish step before calling
them. Revisit receivers at I.13 and module organization at I.24.

## I.13–18 · What state survives the call?

| ID | P and M in the same project | T and instructor check |
|---|---|---|
| I.13 | Give the oscillator Hertz and SampleRate newtypes. Read phase by shared reference, advance by exclusive reference and consume a separate render record by value. Explain derives locally. | Start at zero and compare two two-frame calls with one four-frame call. Move a vector field from a record without a custom destructor and read its untouched sibling. Predict the failed whole-record use and explain the restriction with a custom Drop implementation. |
| I.14 | Model note-on, note-off and waveform selection with enums. Destructure a note with a match and use a conditional pattern for one case. | Add a waveform and diagnose an incomplete exhaustive match without a catch-all arm. Restore coverage and verify note-off silences the next gated sample. |
| I.15 | Recover from missing data and failed I/O with Option, Result and error propagation. Read back the fixed writer format. Replace the writer’s panic path with explicit errors. | Distinguish clean end of data, a truncated frame, unsupported format and a path already in use. Recover without overwriting. Check decoded frame count and integer peak. Defer general WAV support. |
| I.16 | Start with a loop. Replace the envelope calculation with a closure. Trace a shared gain capture, an exclusive counter and a moved non-Copy buffer separately. | Explain when the counter is reusable. Move the buffer into a closure that returns it by value and predict why the second call fails. A move capture alone does not dictate call count. |
| I.17 | Compare explicit loops with shared, exclusive and consuming iteration. Identify the concrete item type in each pass and when the vector remains usable. Compute peak, RMS, equal mix and DC removal. | For [0.5, −0.5] peak and RMS are both 0.5. For [−0.5, 0.25] the absolute peak is 0.5 despite a signed maximum of 0.25. Require RMS within 0.000001 FS of √(5/32), distinct from mean magnitude 0.375. Mix equally with its inverse for silence. Removing the mean of [0.5, 0.25] gives [0.125, −0.125]. Detect an unused lazy adapter and a read after consuming the vector. |
| I.18 | Use separate concrete implementations of a mutable stage trait for gain and one pole. Explain default behavior and revisit derives. Trace each state update before reading the output. | For the pole, start at zero and move one quarter of the distance to each input. With [0.5, 0, 0] expect [0.125, 0.09375, 0.0703125]. A second silent instance stays at zero. Split after frame one and require the same continuation. |

Introduce callable trait names only as a preview. Keep each iterator item
concrete until associated types at I.20. Use separate concrete callers
at I.18 so I.19 can motivate the generic runner. See the Rust
[closure reference](https://doc.rust-lang.org/1.88.0/reference/types/closure.html),
[slice methods](https://doc.rust-lang.org/1.88.0/std/primitive.slice.html)
and [iterator contract](https://doc.rust-lang.org/1.88.0/std/iter/trait.Iterator.html).

## What counts as evidence

The [pilot](../pilot/README.md) uses replacement snapshots. Its A, B1,
B2 and C exercises inform I.03, I.07, I.09–10 and I.18 respectively.
Its [reported successes](audits/AUDIT_REGISTER.md#m2-human-trial-update)
cover macOS and Windows via WSL. They do not establish native Windows
operation or validate this continuous sequence.

For the [M3 replay](PEDAGOGY.md#independent-release-replay) retain a
fresh start, each working revision and the transition to the next one.
Each authored task still needs a separate prompt, starter, worked answer,
wrong-answer control and independent check. Require the I.05 overflow,
I.07 file failure and I.17 source-reuse cases even if the three pilot
entries pass. Record any help and retest assisted steps. Keep the
[scope and pacing decisions](ROADMAP.md#dependencies-and-scope) open.
This proposal grants no live, native, publishing or distribution approval.
