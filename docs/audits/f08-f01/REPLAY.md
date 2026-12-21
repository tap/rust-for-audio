# Coordinator checks · 2026-12-21 UTC

These checks corroborate the independent reports. The coordinator worked on the proof and coordinated the original native experiment. This record does not add a tenth independent vote.

## [PR #5 at 8d1416b](https://github.com/tap/rust-for-audio/commit/8d1416b64182c2b4ecb61b4ef440623185b62993)

Use a disposable checkout for each change, with the candidate's setup complete. Local Debian 13 x86-64, Rust 1.88.0, Python 3.12.14 and mdBook 0.4.52. No altered files were pushed. The standard checks below run from the repo root.

```bash
bash tools/check-rust.sh
python tools/proof.py
python -m unittest discover -s tools
```

### Printed commands · G1 · R1/R6 · V04–05, V16

Change only the package name on line 18 of `book/volume-1/src/gain.md` from `gain` to `gain2`. Running that printed command exited 101 because the package did not exist. All three standard checks passed, including ten tests. The script runs its own commands and `tools/proof.py:141–148` counts code blocks but compares only Rust listings. The original command works. This is a drift risk. Compare every shell block against reviewed argument lists, including working directory and expected exit status. Run only the reviewed commands. Require a command-only change in the manuscript to fail at the affected step.

### PDF order · G2 and G3 · R2/R6 · V16

Build the clean proof. Parse the generated chapter with the same Beautiful Soup parser as `tools/proof.py:141`. Exchange only the text of the second and third Rust code blocks inside the article, keeping both headings in place. Render a separate PDF with the same stylesheet and base URL as lines 149–150. Call `check_pdf` with this PDF and the original `check_sources()` result. It passed. Poppler layout extraction showed a borrow under the compile-fail heading and a move under the repair heading. This isolates the PDF checker. The original HTML and PDF have the correct order.

At lines 114–128, either listing may match anywhere on page two. Compare complete, bounded code blocks in reading order against the expected ID and class. Test reversed listings, a repeated listing and extra code within a block. Each must fail at the correct ID.

### Release profile · G1 · R2 · V04/V08

In `examples/gain/src/main.rs` multiply the existing scale factor by 1 in debug and ½ otherwise using `cfg!(debug_assertions)`. Enable the test module only under `all(test, debug_assertions)`. The Rust script passed with zero release tests. Running `cargo run --release --offline --locked -p gain` gave peaks of ±0.25 at frames 2 and 6. Debug retained ±0.5. See the compiler, DSP and verification reports for the related ignored-test case and closure checks.

The publishing proof and all ten tests passed in this altered state. Restore the source before the following control.

### Input inventory · R7 · V17

In the clean checkout create a harmless text marker named `book/volume-1/src/__pycache__/local-only.so`. Run `python tools/proof.py`. Save the resulting record digest outside the output directory and copy the entire directory to a separate temporary path. Run the rehearsal verifier on that copy with the original candidate commit, the saved digest and the simulated clean-rebuild identity.

Observed `dirty=false`, a recorded output at `html/__pycache__/local-only.so` and a successful verification. The filename is synthetic. No native binary, private material or deployment was involved. This test gives the verifier a faithful record of a contaminated build. It does not alter an already verified bundle. The checks for post-build substitution should remain.

## [PR #6 at 393fde4](https://github.com/tap/rust-for-audio/commit/393fde476d261b9666bfc52bf60f256cb1e9d413)

Some reviewer sessions ended without recoverable native exit status. Their reports retain that limitation. In a separate local replay, verified the authorized checkout at `d98523026da5c09570cbcccb02450ed704ae1dd9`. Ran `bash tests/f01/run.sh ../catenae-f01` from the clean PR root on Debian 13 x86-64 with GCC 14.2.0. The archive check passed, the runner exited zero, the final test marker appeared and all eleven printed file digests matched the record. No upstream source, artifacts or raw logs accompany this review.

I checked the contract references in F01-CAT-01 against the pin, including CAT-STAGE-012, CAT-CHAIN-003 and CAT-CHAIN-010. The passing probe shows different internal call lengths. Its output encoding changes the audio when only the partition changes. The observed schedule remains useful, but a conforming trace needs an independent record of call lengths. No F02, hosted native execution or distribution claim follows.
