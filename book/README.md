# Rust for the Audio DSP Engineer

**Collected reader draft · I.01–IV.34**

Treat pull request previews as untrusted. Run these commands only
from a trusted, independently reviewed checkout. Automated builds
stay private pending [distribution review](../tools/READER.md#distribution).

Read [the opening](edition/opening.md) or enter at a volume boundary
with a fresh, writable copy of the repository. Save the revision as
part of your notes. Keep the terminal and your editor on the same
copy of the files. Commands assume Bash and a local, trusted checkout.

## Follow a sound through the book

1. [Rust & Sound](../foundations/README.md) begins with a terminal
   and ends with a score for 72 notes. You can start here with no Rust
   experience. Follow the [lesson index](../README.md#read-the-current-rust-lessons)
   through [Glass Harbor](../foundations/CAPSTONE.md).
2. [Composable Audio Systems](volume-2/README.md) revisits that signal
   in a typed engine. Complete six repairs. Predict the reset and
   the latency before comparing static and runtime paths. Read
   [the four-frame exercise](edition/bridge.md) at the handoff.
3. [Visual Audio Programming](volume-3/README.md) starts with the
   same score syntax used in the final compiler. Open Fold's
   `book/volume-3/desk/index.html` locally. Keep [the desktop lab](desktop/README.md)
   separate from the browser walkthrough.
4. [The Audio Compiler](volume-4/README.md) starts from an exported
   expression and a reference trace. Compile it into operations and
   explain why the accepted delay retains its history after a rejected edit.
5. [Bring the projects together](edition/tour.md) with a full render,
   then [review the execution boundary](edition/closing.md).

Prepare the pinned development tools first. The baseline here is x86-64
Linux GNU, Rust 1.88.0 with Clippy and rustfmt, Python 3.12, GNU C++17,
binutils and Node.js (local test with 24.22.3). The optional Tauri
build uses a different, separately locked workspace. The browser and
headless exercises work without a desktop SDK, LLVM development packages
or a sound device. Follow the [setup instructions](../docs/PILOT_SETUP.md)
through preflight only. The earlier pilot exercises are independent.

## Check the projects

Run each command from the repository root. Use new destinations for
WAV files. The complete rendering test creates a fresh temporary project
for the synthesizer, uses the frozen Cargo packages for II and IV,
and compares the engine, JavaScript and Rust results.

```bash
python3 foundations/verify.py
bash book/volume-2/verify.sh
node book/volume-3/check.cjs
bash book/volume-4/verify.sh
python3 tools/tour.py
```

An unsuccessful command means stop and investigate. Read the
[Volume I replay](../foundations/REPLAY.md) and each volume's README
for narrower checks. None of these commands opens an audio device,
requires Catenae sources or runs a JIT.

## Build the readers

Use the [reader environment](../tools/READER.md#build-locally)
with Pandoc, Poppler, DejaVu fonts, Pango and the digest-pinned Python
packages. Start in a clean checkout with the virtual environment active.

```bash
python tools/edition_tests.py
python tools/edition.py
(cd target/edition && sha256sum --check Rust-for-Audio.sha256)
```

Open `target/edition/Rust-for-Audio.pdf` or `Rust-for-Audio.html`.
The book and its worked answers are readable offline. External links
point to documentation or the exact source revision on GitHub. For
a single volume append `--volume 2` to the second command, choosing
1, 2, 3 or 4. The combined render includes the cross-volume music lab.
For a private reading kit, run `python tools/edition.py --offline`.
The `-offline` HTML embeds the linked files as selectable text.
The companion PDF points to a file index for use alongside a copy of
the source tree. External documentation still requires internet access.

Keep the original [Volume I trial](../tools/READER.md) distinct from
the collected edition with inline source excerpts and answers.

The [assembler](../tools/edition.py) checks lesson order, the
[excerpt manifest](edition/excerpts.tsv), real source anchors, local
file links, internal targets, shell syntax, print bounds and selectable
PDF text and relative indentation. A [separate inventory](../tools/edition_inventory.tsv)
pins excerpt identities, content hashes, check names and expected
errors. For compiler failures, the assembler also checks that Rust's
primary and secondary spans are visible. Review changes to the inventory
against the companion checks and run those checks separately.

It reads the same revision for the two formats. Source
excerpts remove only common indentation and blank edge lines. The
book's blocks of terminal commands are for Bash. Some fail deliberately
during exercises. Copy from the HTML if your PDF viewer changes spaces.

For separate, searchable chapter sites, install mdBook 0.4.52
([MPL 2.0](https://github.com/rust-lang/mdBook/tree/v0.4.52)).
Run `python tools/chapters.py` in the same environment. It stages
the original Markdown, rewrites source destinations, runs mdBook build
and test and writes `target/edition/chapters/volume-N/index.html`.
Move an existing chapters directory aside before rebuilding. The sites
retain the original chapter organization. Use the collected reader
for the extra embedded excerpts. The historical `volume-1` directory
contains the short [publishing test](../tools/README.md).

## Scope of the evidence

The device lab and real Catenae and LLVM experiments have their own
prerequisites. Follow [F01 permissions](../tests/f01/README.md#rights-by-operation).
The [offline bridge](../tests/f02/README.md) exercises an actual
confined C++ chain. The [embedded Clang fixture](../tests/f03/README.md)
uses original arithmetic templates and stops at ORC definition. It
does not compile an editor graph into a callable Catenae kernel.
No generated native calls, live replacement, hardware guarantees,
distribution rights or release tags are implied. See the
[roadmap](../docs/ROADMAP.md) for the separate acceptance gates.

See the [integration review](../docs/audits/experiments/collection.md)
for the independent checks, faults found and retest results.
