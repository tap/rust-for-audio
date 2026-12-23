# Build the Rust foundations reading draft

**Pull request previews are untrusted.** A checksum or a green job
does not authorize the commands printed in the book. Use a trusted,
independently reviewed checkout before running any code.

The [reader](../.github/workflows/reader.yml) runs on main, manual
dispatch and through the [PR workflow](../.github/workflows/f08.yml).
For a same-repository PR it tests the proposed merge revision. All paths
including curriculum-only changes require matching Rust, publishing
and collection reports. Forks skip the collection job and cannot
receive a passing aggregate result. No job receives deployment rights,
inherited secrets or persisted checkout credentials. No PDFs are
uploaded.

## Build locally

Start from a clean checkout in Bash on x86-64 Linux with Git, Rust
1.88.0 including Clippy and rustfmt, Python 3.12 with venv, Pandoc 3,
Poppler, Fontconfig, dpkg-query, Pango and DejaVu fonts (core and extra). The [workflow](../.github/workflows/reader.yml)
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
dependencies. The workflow pins
[checkout v4.2.2](https://github.com/actions/checkout/tree/v4.2.2)
by commit. System package revisions and PDF bytes may vary by host.

## Distribution

Keep the reader builds private. Both builders check the PDF for
unexpected typefaces, report embedded subsets and include the system
DejaVu notice. The logs identify the host font packages and selected
file digests. The font list checks family and style. It does not
approve a package revision or establish rights.

Before enabling uploads, record the owner's distribution scope,
review each actual package version, font file digest and applicable
notice against the generated PDF, and require a trusted rebuild and
artifact verification under [V17](../docs/VERIFICATION.md#release-trust-and-permissions).
Review the chapter sites separately. No book or code license choice
follows from preparing a private draft.
