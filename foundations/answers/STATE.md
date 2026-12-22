# I.13–16 · Worked answers

Finish the [four tasks](../STATE.md) first. Compare the code as well
as the traces. A matching answer for one input can hide a state reset
or a lost error.

## Q · Preserve the phase

[Phase answer](phase.rs). `split.samples` moves the vector, leaving
`split.end` available. Calling `split.finish()` would need the entire
take. Call `full.finish()` instead. The starter then restarts at zero
between the two blocks. It produces 0, 0.125, 0, 0.125 FS and ends at
½ cycle. It even resets before an empty last slice.

Remove the extra phase assignment. The oscillator itself carries the
next phase. Both paths give 0, 0.125, 0.25, 0.375 FS and finish at
phase zero. With an eighth-cycle step from ¾ cycle the phase must wrap
after two frames, giving 0.375, 0.4375, 0, 0.0625 FS regardless of cut.

## N · Leave an unrelated release alone

[Note answer](note.rs). The omitted square-wave arm let a valid
waveform go unhandled. After the repair the gate opens on key 69.
At phase ¼ the ramp gives 0.125 FS. Releasing 81 leaves it open.
At phase ½ the square gives −0.25 FS. Releasing 69 silences the
next sample. The starter then reopens on a second release of 81.

Require **both** a previously open gate and a different key to stay
open. The last two samples are zero. After note-ons for 63 and 64,
releasing 63 leaves 64 active. Releasing 64 closes the gate.

## R · Preserve the earlier render

[Recovery answer](recover.rs). Read 960 frames, peak 2,048 counts.
Reopening the output for fresh creation fails. The starter propagates
`AlreadyExists` through `?` and the caller reports it. Match the result
inside `recover`. A fresh write returns `Ok(true)`. Convert only an
`AlreadyExists` error to `Ok(false)`. The caller prints `saved false`
for this occupied path. A missing parent can give `NotFound` and must
stay an error. Never retry by truncating the original.

At the end of a complete file, `next` returns `Ok(None)`. A missing
second byte of a declared frame gives `Err` with `UnexpectedEof`.
`run` propagates a read error to `main` before attempting a save.
These demonstrations report failures in text and can exit successfully.

## E · Separate capture from consumption

[Envelope answer](envelope.rs). The length is 4 on both calls.
`inspect` owns the first vector and borrows it to read its length.
Returning the second vector moves it out of `deliver`. The first
call consumes that closure. Remove the second call.

At constant half gain both paths produce 0.25, −0.125, −0.25, 0.125 FS.
Use the mutable closure to halve the scaled value again at even counts.
Frames 0 and 2 receive quarter gain. Frames 1 and 3 receive half gain.
Expect 0.125, −0.125, −0.125, 0.125 FS on both paths, with four frames
processed on each. Resetting at the split would give −0.0625 FS on
frame 1. The caller can read its counter between calls. Within `process`
the closure needs exclusive access through the last use of that capture.
The closure supports `FnMut` and `FnOnce`.
