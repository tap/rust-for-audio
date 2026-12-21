## M2 newcomer review at 07c96a6

Desk predictions from pilot/README.md, starters and guides only. No builds or human trial.

**A.** After the generated greeting, both guide/sample.rs and starter/sample.rs after editing should print `0.250`. Half of sin(π/6) and a quarter of sin(π/2) both give 0.25 mathematically. Require the imported constant, computation and token explanation. Copying the guide unchanged passes a line comparison.

**B1.** A quarter cycle per frame at 48 kHz gives 12 kHz. Original samples approximate 0, 0.125, 0, −0.125. Missing `out` prevents creation. After making it under `$LAB`, expect a successful silent run. A repeat encounters the existing file. Require 960 frames (20 ms), peak 0.0625 FS and repeating PCM 0, 2048, 0, −2048.

**B2.** C++ runs silently. The cast produces an xvalue. The reference aliases the original until move construction and still refers to the moved-from object afterward. Rust moved.rs fails before printing (E0382). In buffer.rs the copied 0.5 remains usable twice, the destination owns both samples and the reassigned source goes from [0.125] to [0.0625]. The later shared read in alias.rs conflicts with exclusive borrowing (E0502). Printing first shows [0.5]. Require `samples: &mut Vec<f32>`, signed multiplication once per element including empty input as a no-op, unchanged allocation and caller access after return.

**C.** Iteration prints 0.5, −0.25, 0.25, −0.125 on successive lines. Reuse follows each borrowing loop. Consumption requires reinitialization. Starting at zero, adding a quarter of the residual yields successive states and returns 0.125, 0.09375, 0.0703125, −0.072265625. An independent silent instance stays zero.

**Likely blockers.** Entry B introduces named format capture implicitly and never pairs an exclusive vector parameter with a caller before B2. The alias repair lacks an execution command. Entry C never demonstrates slice conversion. Writer receivers and errors explicitly wait until I.13 and I.15. The helper’s remaining implementation needs a named destination under docs/PEDAGOGY.md’s reader contract. Independent completion and pacing remain unverified.

## Re-review at f12cd67

By inspection, Entry A’s guide now predicts `0.125`, distinct from the required `0.250`. Its token walkthrough still names `0.5_f32` where guide/sample.rs uses `0.25_f32`.

Entry B addresses the prior gaps. It explains named capture, assigns writer internals to I.15 and supplies the alias rerun. Guide/lend.rs pairs the exclusive parameter and call before B2. Expect `[0.0, -0.25]` because the caller retains its vector. Binding mutability alone leaves by-value transfer unchanged.

Entry C now demonstrates slice conversion and receiver mutation. Expect two ticks and the same four printed lines. The counter itself is neither printed nor checked in guide/iteration.rs, so the displayed run cannot confirm that prediction. No builds or human trial.

## Final desk check at cf9ffb7

Both residual findings close by inspection. Entry A’s walkthrough now matches `0.25_f32` in guide/sample.rs. Entry C asks for a fifth line and explains its formatting. Guide/iteration.rs prints the counter after two calls to tick, so expect `frames 2`. No builds or human trial.
