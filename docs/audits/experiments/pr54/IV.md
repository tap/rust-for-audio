# PR #54 · Volume IV re-review

**Ready for owner review on all four original criteria.** The additional low-priority explanation issue passed independent retest on the integrated revision. 2026-12-23 UTC · Independent compiler, DSP and verification review · candidate `a15af50f6aefff5b81b27bfef1b7b455c1282fc0` against `112df415be149bf5d4281599fbb4c550582b129b`. Owner disposition pending. Paths relative to `book/volume-4`.

## Reproduction

Used a disposable archive of the candidate. Only `lab/src/{lessons,second}.rs` changed under `lab` between pins. For prior behavior I restored both files from the earlier pin. Each fault was tried separately. Bash 5.2.37, CPython 3.12.14, rustc 1.88.0 (6b00bc388, LLVM 20.1.5), Cargo 1.88.0 (873a06493), x86_64-unknown-linux-gnu. Standard target features, frozen local crates.

```bash
export CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
rustc +1.88.0 -vV
cargo +1.88.0 tree --manifest-path lab/Cargo.toml --frozen
python3 -I inspect_kernel.py
NN=08 # Select 08, 12, 13, 18 or 34 for the affected lesson.
bash run.sh lesson "$NN"
cargo +1.88.0 test --manifest-path lab/Cargo.toml --lib --frozen "iv_${NN}_" -- --nocapture
# Restore the supplied source before the full suite.
bash verify.sh
```

Used the debug command for prior controls and additional variants. The numbered release command exercised each original fault and passed all five restored lessons. The restored suite exited 0 with 34/34 in debug and 34/34 in release, plus successful inspection, format, check and lint steps.

## Criteria and evidence

- **IV.08 · RUST-07 · medium · met.** `src/08.md:9–17`, `lab/src/lessons.rs:125–135`. Starting history at −0 in `lab/src/machine.rs:94` formerly passed with reversed signs. It now fails line 131. Normalizing zero after multiplication fails line 132. Normalizing only on entry to the ring leaves startup intact but loses the last negative zero, failing the full trace at line 133. Restored startup bits were `00000000 80000000`.
- **IV.12–13 · CPP-07, EDIT-04 · medium · met.** `src/12.md:9–17`, `src/13.md:7–28`, `lab/src/lessons.rs:169–183`. The host and local crate checks and the distinction between ABI and symbol naming precede the linked calls. Adding separate stderr markers inside `scale` and `witness` in `lab/kernel/src/lib.rs:6–13` gave no markers for the starter expression or lessons 01–12. Both appeared at 13. Removing `- 1.0` formerly broke 12. Now 12 passes and 13 fails at line 182 with one instead of positive zero. Substituting addition for multiplication in `scale` fails 13 alone of the pair. Dropping the C convention on `witness` produces E0308 before execution.
- **IV.18 · DSP-04, JIT-01, VER-04 · high · met.** `src/18.md:9–19`, `lab/src/second.rs:23–43`. Independent nearest-even rational rounding after each factor gives the observed first mismatch `(2,1,0)`, with zero replacements. Reversing the gains fails with `(6,2,1)`. Rejecting subnormal inputs at `lab/src/machine.rs:100` and truncating the coefficient to `(*q / 2) as f32 / 4.0` at line 54 formerly passed at input 3. Now the count and +1 FS checks respectively reject them. Silently flushing gives `(3,0,1)`. Combining two scale ops into one leaves no mismatch. Both fail, as do a zeroed first gain and a false replacement count at input 2.
- **IV.34 · JIT-02 · medium · met.** `src/34.md:15–21`, `lab/src/second.rs:262–286`. After `lab/src/studio.rs:78`, when both owners exist, copy retired history and cursors to active via a helper using `lab/src/machine.rs:125–126`. Formerly accepted, this now leaks ¼ at output two and fails line 285. Copying only history leaks ¼ at output one. Reinitializing active state on rejection loses ¼ at output three and fails line 275. Changing the final gain to −2 failed until the last pair was changed to −⅛ and +1/16.

## AUD-54-IV-RR-01 · Low · R2/R5 · IV.13 · Repair verified, owner disposition pending

On `a15af50`, `answers.md:57` attributes rejection to the missing addition. Repeat the subtraction edit and run `python3 -I inspect_kernel.py`. It exits 1 with `IndexError` at line 17, before the operations check on line 18. Emitting the IR with lines 30–33 shows LLVM made `witness` an alias of `scale`. The numbered test still diagnoses the arithmetic correctly. Clarify the answer and explicitly diagnose a missing witness body. Close when the alias case reports that cause without a traceback, the fast-multiply control still fails for operations, and restored inspection passes.

**Independent follow-up · 2026-12-23 UTC · criterion met.** The only Volume IV changes from `a15af50` to `ed26fac74b347aaeb21984302845ea49953f94f3` are `answers.md:57` and `inspect_kernel.py:13–16,23–25,42–51`. In a fresh archive of the latter, removing the subtraction produced the alias in emitted IR. The inspector exited 1 with only `inspection failed: missing witness body (possibly an alias)`, matching the revised answer. Changing just the witness multiply to `fmul fast float` in the restored IR text made `check` reject it for `operations`. Before and after restoration, `python3 -I inspect_kernel.py` passed with identical output.

**Limits.** Offline instruction plans and typed ahead-of-time Rust fixtures only. No unsafe, generated native, device, live concurrency, packaging or human trials. F01–06 and V14 native evidence remain separate.
