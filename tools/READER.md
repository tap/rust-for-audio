# Download the Rust foundations reading draft

Open the [main PDF runs](https://github.com/tap/rust-for-audio/actions/workflows/reader.yml?query=branch%3Amain+event%3Apush).
Sign in to GitHub, choose the latest successful push and select
**Rust-for-Audio.pdf** in **Artifacts**. The run summary also links to
the PDF. Check the short commit on the cover against the revision on the
run. If a newer run is pending or failed, the previous copy covers an
older revision. GitHub retains these drafts for 30 days, subject to
repository limits.

The [workflow](../.github/workflows/reader.yml) builds after pushes to
main and can be run manually. Same-repository pull requests touching
lessons, the index or renderer also get a separate draft at their head.
Use the main run for merged lessons. Each run uses a fresh hosted Linux
runner, read-only repository access, no persisted checkout credentials
and no shared build cache. It uploads only the PDF, after the continuous
offline lesson replay, index checks and PDF text checks pass.

## Build locally

Start from a clean checkout in Bash on x86-64 Linux with Git, Rust
1.88.0 including Clippy and rustfmt, Python 3.12 with venv, Pandoc 3,
Poppler, Pango and DejaVu fonts. The [workflow](../.github/workflows/reader.yml)
lists Ubuntu packages. Prepare the development environment online.

```bash
rustup show active-toolchain
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --no-cache-dir --only-binary=:all: --require-hashes -r tools/requirements.txt
```

Then run these checks from the checkout root. Stop on any failure.

```bash
python3 foundations/verify.py
python tools/reader_tests.py
python tools/reader.py
```

Open `target/reader/Rust-for-Audio.pdf`. Compare the reported SHA-256
with your local PDF. The same command writes `Rust-for-Audio.html` beside
it with inline styles and the same lesson text. Read either file offline.
Links to the source files and worked answers need network access. A local editor can pass the full Git commit ID of
another trusted lesson revision as the sole argument to the last command.
That renders the indexed text at that revision with the current renderer.
It does not replay the other revision. Check out that revision separately
for the corresponding lesson tests. Automation always builds its checkout.

## How a lesson gets into the PDF

Add one numbered entry to the [project index](../README.md) and its
module to the top of `foundations/`. Use a range such as I.01–04 or a single ID such as I.26.
Follow the existing heading format. The renderer checks contiguous IDs starting at I.01
against the actual headings and all top-level Markdown files except
`REPLAY.md`. Worked solutions stay in the linked answers directory.
Keep commands short enough to print. The renderer wraps long Cargo
checks after the shell's logical AND operator.

[The builder](reader.py) reads regular Git blobs, converts Markdown
with raw HTML disabled and binds local links to the lesson revision.
Poppler extracts the PDF in content order. Checks compare prose without
whitespace, list items, table cells, headings and individual command
lines with internal spacing preserved. Layout checks depend on the
pinned WeasyPrint version. Inspect the rendered pages as well.

This is a reading draft under R6 and V16. It includes lesson text and
links to source, answers and verification notes. It does not embed a
complete checkout or exercise every link online. Keep the
[two-page publishing proof](README.md), device trials and native
experiments separate. No release, deployment, rights decision or
cross-platform guarantee.

## Build inputs

[Python wheels](requirements.txt) are pinned by version and digest.
[WeasyPrint 66.0](https://github.com/Kozea/WeasyPrint/tree/v66.0)
uses BSD terms. [Pandoc](https://pandoc.org/) uses GPL terms. See
package notices for system libraries, fonts, Poppler and Python
dependencies. The workflow pins [checkout v4.2.2](https://github.com/actions/checkout/tree/v4.2.2)
and [upload-artifact v7.0.2](https://github.com/actions/upload-artifact/tree/v7.0.2)
by commit. Both actions use MIT terms. The latter supports a single
unarchived PDF and requires GitHub authentication to download.
System package revisions and PDF bytes may vary by host.
