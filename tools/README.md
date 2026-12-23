# F08 · Can one tested example survive both publishing paths?

The original F08 evidence below covers the gain fixture. The current
PR workflow additionally requires a collected-reader report for the
same candidate tree and revision, with its own feature label. A
missing, skipped, cancelled, failed or stale report blocks the final
check. See the [reader policy](READER.md). This workflow does not
configure repository branch protections or grant release approval.

**Yes for this fixture, pending review.** [M1](../docs/ROADMAP.md) tests the plumbing for R1–2. The [two-page sample](../book/volume-1/src/gain.md) is outside lesson numbering. It assumes previously introduced Rust syntax. It cannot establish beginner pacing or transfer. Those need M2.

## Replay

Use a fresh checkout with Git, rustup, a C linker, Bash, curl, tar, CPython 3.12 with venv and pip, Poppler tools, Pango with FreeType and DejaVu on x86-64 Linux. See [CI](../.github/workflows/f08.yml) for Ubuntu 24.04 packages. From the repository root, first provision dependencies online.

```bash
rustup show active-toolchain
python3.12 -m venv .venv
source .venv/bin/activate
bash tools/setup-proof.sh
```

Run the following in that environment. After setup these commands also work offline. For local HTML review serve only the generated HTML directory on loopback.

```bash
bash tools/check-rust.sh
python tools/proof.py
python -m unittest discover -s tools -v
python -m http.server 8000 --bind 127.0.0.1 --directory target/f08/html
```

Open [the example](http://127.0.0.1:8000/gain.html) and compare with `target/f08/gain.pdf`. Retain the build's `evidence.json`, `samples.json` and `diagnostic.jsonl` locally. Discard results after any failure. The scripts and manifest are specific to these paths and one target.

## V16 · Is the half-gain trace visible in the finished PDF?

An embedded image with the right dimensions can still be hidden.
[The page check](proof.py) renders the first A4 page with Poppler
`pdftoppm` at 1,630 pixels high. On a single shared baseline it looks
for both trace colors at the six nonzero frames. Each 13 × 13 window
needs at least 24 pixels within 16 levels per RGB channel. The window
allows for antialiasing. Searching vertically accommodates small shifts
in preceding text. Changing the stylesheet, palette, sample or page
size calls for fresh inspection and calibration.

2026-12-21 UTC, `ba9e28a`, Linux x86-64, CPython 3.12.14, WeasyPrint
66.0, NumPy 2.5.5, Pillow 13.0.0 and Poppler 26.05.0. The proof and
all 25 tests above passed. The [controls](test_proof.py) rejected an
invisible, quarter-size or reflected plot and five substituted gains
with the correct caption. Both pages rendered at 815 pixels high
matched the visually inspected pages. The input and output peaks,
legend, code and commands were legible. See the [independent
review](../docs/audits/experiments/publishing.md).

This samples markers only. It can miss small changes, damaged lines
between markers or obstructed labels. Keep exact sample comparisons,
manual page review and separate accessibility checks.

## Revisions for [audit #7](https://github.com/tap/rust-for-audio/pull/7)

Run the full replay above, including the negative controls. The data below under **Original observations** describe the pre-review build. Use the revised candidate's `target/f08/evidence.json` for its own hashes. The audit register tracks re-review by commit.

- **G1** requires the exact named regression to execute successfully in the gain binary test target in both profiles. A namesake integration test cannot substitute. Check both binaries against the complete trace. Omission, ignore and wrong release-only output have distinct controls.
- **G2** uses the entire standalone fixture without hidden setup. Verify the moved binding, move and final read by their byte ranges relative to the anchor, with the pinned diagnostic in both compilations. The SHA-256 of the reviewed G2 excerpt includes the trailing newline. Refresh it only with review of the fixture and spans. Reject a changed type, a partial move and a same-coordinate error in setup. **G3** must insert the single shared borrow. A clone, including shadowing after the borrow, fails.
- Compare reviewed shell commands against the source, HTML and printed text. Execute only the reviewed argument lists. The proof uses Poppler layout extraction with this specific stylesheet. Only code has a left indent. Each heading owns its entire set of indented lines, including commands. Ignore empty lines, trailing presentation spaces and common indentation. Reject swaps, repeats, extra lines and a missing caption or image. The original image check covered page and pixel dimensions. Visual review remains necessary.
- Stage only the seven reviewed book and listing files for mdBook. Reject links in those paths. Compare generated HTML assets with [the expected paths](html-assets.txt) before recording hashes. Test both ignored pre-build inputs and unexpected outputs introduced before recording, as well as later substitutions. This limits the paths crossing the boundary. It cannot authorize the content of approved paths or authenticate the builder.

## Original observations

Tested commit `5e58f24bfbe03d0b6895fb2fdc7d532ea18d19d2`, clean detached worktree, Debian 13, x86_64-unknown-linux-gnu. Rust 1.88.0 (6b00bc388), edition 2024, stock debug and release profiles, default features, no extra flags or dependencies. The only member is the gain binary. No library doctests apply. V05 uses mdBook tests and independent source comparisons.

| Check | Prediction and replay |
|---|---|
| V01–04, V08 · G1 | Formatting, checking, Clippy and the named debug and release regression passed. The nine-frame stimulus has extrema ±1 at indices 2 and 6. Multiplying every value by ½ gives ±0.5 at those indices. All nine dyadic results matched exactly. The plot consumes the program output. No stochastic, device, timing or general floating-point claims. |
| V04–05 · learner change | The printed G1 commands passed. A quarter-gain edit failed the named test with a correct copy present. Restoring half gain passed. Renaming the test stopped verification. |
| V06 · G2–3 | Printed commands and structured checks agreed. One E0382 at moved.rs line 6 column 15, then two identical lines from the repaired program. Wrong location, extra error, unexpected success and broken repair all rejected. |
| V05, V16 · rendered code | mdBook test and build passed. Resolve file, class and unique anchor independently of the manuscript. Compare HTML code text after stripping final newlines. Poppler layout extraction ignores empty rows and right padding and removes a common left margin. Indentation and tokens on nonempty lines must match. Exchanging a valid include and reusing the previous PDF after a symbol rename both failed at the expected listing. |
| V16 · visual | Local Chromium loaded the chapter, navigation, styling, fonts and labeled plot over loopback. Both A4 pages inspected. Selectable code fits without wraps. Three DejaVu subsets are embedded. No full accessibility review. |

### CI and release boundary

The original two-job proof below now also requires the [collection](READER.md).
Every PR selects the Rust and publication jobs. Same-repository PRs also
run the collection regardless of paths. The final job runs even on failure
and requires successful reports from all three jobs for the candidate
merge SHA, Git tree, target and respective feature labels. A skipped
collection on a fork cannot satisfy that check. Simulated docs, lock and full cases passed. Missing, skipped, cancelled, failed, stale, wrong-input, target and feature results blocked. This only checks consistency. PR code can modify its own workflow. Review workflow changes independently before trusting a revision.

[Hosted run 50865054872](https://github.com/tap/rust-for-audio/actions/runs/50865054872) passed. Rust took 13 s, publication 63 s in parallel and the final check 4 s. No project cache restore, save, upload or deployment. Disposable hosted runners use contents read, no persisted checkout credential, no requested secrets, no write or identity permission. Runner images and apt repositories can change. No branch protection configured by this experiment. Job timeouts and cancellation constrain cost.

The local rebuild used a new checkout directory and plot cache, existing verified tool installations and no PR outputs. Rust took 5.09 s, first proof 16.65 s, ten tests 15.68 s and repeat proof 8.06 s with local build outputs retained. Single observations, excluding installation. Local rehearsal only, on the same host. No release authority or signed provenance.

| Local input or result | SHA-256 |
|---|---|
| rustc | `ac3e92e45fe15c789939deedf7614f4f9578cc9609cb9ead39c9b1808a316c5b` |
| Cargo | `de9be4299324f5c1f5d12103792d35e8b8ab195df3a374194b8ffc33562c7e3d` |
| mdBook | `29b7e5ba01321e3bbc4487012544cea516f01377ffd1e26b4adeed9b8ed875a9` |
| Python lock | `91c546cc581a36e24dfa9b8e7109a8bf08ba61f810845e72dbc9b417884775ac` |
| gain.html | `1875ac81881e57e2f7ae9e9b999a93384499e9e51a7ba395728dea8280fa9bdb` |
| gain.png | `c1c832bd6a637746db6b37c477bfc76afaa9cad5a8f34597685f0840de63cb92` |
| gain.pdf | `13692b253dd3680b40039ca253e778e891781d355a7ccf2f50dbb9fa4d635554` |
| evidence.json | `d9e7e830d844defa6f37c400c5f63e64a54e610c7528a719c13953be37a7d92d` |

For an isolated dry run, retain the expected revision and evidence digest separately at build time. Pass those values from the independent record to the checker. Never derive the expected digest from the candidate under inspection.

```bash
python tools/rehearse.py target/f08 clean-rebuild "$REVISION" "$RECORD_SHA256"
```

A copy of this build passed. Changing origin to `pr`, supplying a stale revision or appending bytes to the PDF failed. Synthetic extra binary, snippet and digest cases also failed. The origin argument simulates authenticated builder identity. Before publication, require an approved immutable revision rebuilt on separate trusted infrastructure, authenticated records and an independent verifier with no project execution. Do not deploy this directory.

## V17 inventory and limits

- [Rust](https://www.rust-lang.org/policies/licenses) via rustup, MIT/Apache-2.0 with component notices. [mdBook 0.4.52](https://github.com/rust-lang/mdBook/releases/tag/v0.4.52) MPL-2.0, archive SHA-256 verified by [setup](setup-proof.sh). Checkout v4.2.2 MIT pinned by commit.
- CPython 3.12.14 and [25 hashed PyPI wheels](requirements.txt) on the local run. Matplotlib 3.10.8 under the Matplotlib license, Beautiful Soup 4.14.3 MIT and WeasyPrint 66.0 BSD-3-Clause. Review transitive wheel metadata and bundled library notices separately, including NumPy, Pillow, font tools and Pyphen dictionaries. System Pango 1.56.3, Poppler 25.03.0, glibc 2.41 and DejaVu 2.37 from Debian. See package copyright records.
- The HTML tree includes mdBook scripts, icons, syntax highlighting and fonts. PDF includes subset fonts and the generated plot. Review each asset, notices, platform libraries, logs, diagnostics, dependency advisories and project licensing before any distribution. No Catenae inputs or outputs participate. No public release, cross-platform or byte-identical rebuild claim. V07 and V09–15 concern later work. V17 clearance remains open.
