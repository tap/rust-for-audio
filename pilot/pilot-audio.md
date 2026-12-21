# M2 DSP review at 07c96a6611c5d95f582f847b556eb7020558ad94

## Predictions from prompts and starters

A prints `0.250` at quarter gain and π/2. B1 fails until `out` exists. Four frames per cycle at 48 kHz give 12 kHz. Doubling 480 frames and halving 0.125 FS gives 960 frames, 20 ms and 0.0625 FS peak. Expect repeating PCM16 values [0, 2048, 0, −2048]. The sine residual near π rounds to zero.

B2 copies a sample and transfers the vector. Reassignment initializes the source. The C++ reference aliases the vector before move construction. Neither the C++ example nor the rejected Rust example prints. Reading a moved Rust source or keeping a shared view live across exclusive access fails. Shortening the shared borrow permits mutation. Gain via `&mut Vec<f32>` scales the original elements once per call, including sign reversal for negative gain, and permits immediate caller reuse. Empty input stays empty.

C prints 0.5, −0.25, 0.25 and −0.125. Only the final loop consumes the vector. Starting at zero, retaining three quarters of the previous state and adding one quarter of each input gives 0.125, 0.09375, 0.0703125 and −0.072265625. Another instance stays silent.

## Verdict

DSP arithmetic passes static review. The solutions and `pilot/checks/pole.rs` agree with these predictions. Exact comparison fits this short dyadic trace. `pilot/guide/writer.rs` correctly packs mono PCM16 little-endian fields, bounds frame counts and finite amplitudes, rounds ties away from zero and checks completion. The abrupt tone is explicitly offline.

Two gaps merit revision before pacing acceptance.

- `pilot/run.py` checks all decoded frames and missing-directory recovery. Replacing `create_new` with truncating creation would still pass. Repeat the successful run against the same file, require failure and compare the bytes against the first result.
- `pilot/README.md` Entry C introduces writable sample references, but `guide/iteration.rs` only reads the receiver. Show a mutable field assignment before transfer and explain `+=` in the debrief. Task A also prints the guided result unchanged, so retain manual expression review.

No builds, playback or learner trials performed. This review cannot establish independent completion.

## Re-review at f12cd6707574573aafb0f249dfacab01f3ec1996

Both findings close by inspection. In `pilot/run.py`, `guides` now requires a failed second creation on the occupied path and verifies unchanged WAV bytes. Truncating creation would fail this check. Entry C explains the frame counter update in `pilot/guide/iteration.rs` before transfer. The debrief gives the expected count of two and explains the residual update. The counter is traced manually. Task A now distinguishes the guide’s 0.125 from the required 0.250 and retains expression review. No builds or learner trials performed.
