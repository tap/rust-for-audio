# One score, three ways to process it

You have a synthesizer, an engine, an editor and a compiler. How would
you find out whether they agree on a piece of music? An impulse is a
useful start. It will not tell you how two renderers round almost a
million signed samples.

## Take a score from the editor

Use the complete source tree in Bash on x86-64 Linux with the volume
prerequisites installed. From the repository root open Fold in a
browser. Select **Root**, then **Show score**. Keep the untouched
`(gain(4)|delay(2))` as your control.

Predict the file length if you let the two stored samples emerge at
the end. Then run the following. Use a new output path each time.

```bash
python3 tools/tour.py --save take.wav
```

The [driver](../../tools/tour.py) builds the worked synthesizer in
temporary storage and verifies the resulting *Glass Harbor* WAV. It
runs Relay's static and runtime stages, the Fold model and the compiler's
operation interpreter. Invalid scores must fail. For the original
score, it also calculates the answer directly from integer counts.
Prepend two zeros, halve each original count and round half counts
away from zero. The result has 950,402 frames.

## Change the path

In Fold import `((gain(-3)|delay(1))|delay(2))`. Read it back with
**Show score**. Change the terminal argument to match that text.
Keep the quotes. They stop the shell from treating the score as a
pipeline.

```bash
python3 tools/tour.py '((gain(-3)|delay(1))|delay(2))' --save edit.wav
```

Which stage carries the last input after the first extra tick? Trace
the two rings separately. The first ring releases the scaled sample
into the second ring on that tick. It emerges two ticks later. Expect
950,403 frames. At low gain the change in level may be easier to hear
than the change in polarity. Verify the sign in the data.

Read the [JavaScript path](../tour/take.cjs) and
[Rust path](../tour/src/main.rs). JavaScript processes one frame at
a time. Rust compares a whole-buffer tree evaluation against the
lowered operations in 127-frame chunks. Both send little-endian
binary32 values to the driver. A difference in even the sign of zero
fails before PCM conversion. The short JSON trace alone would lose
that distinction. The custom score uses the common mono gain and
delay subset. Relay remains the fixed control.

Try `gain(04)`. Neither an invalid edit nor an existing destination
should replace an earlier take. Keep the original and compare the
failure with the revision rules in IV.26. This exercise launches
ordinary offline programs. The compiler executes a bounded operation
list. No generated machine code enters the workbench.
