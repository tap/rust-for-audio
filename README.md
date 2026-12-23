# Rust for the Audio DSP Engineer

**Four-volume teaching draft · 110 lessons**

A four-volume technical book and companion software project for experienced C++ and audio DSP engineers who have never developed in Rust.

| Volume | Central idea | Deliverable |
|---|---|---|
| I: Rust & Sound | A signal | Tested Rust DSP foundations and offline synthesizer |
| II: Composable Audio Systems | A composition | Typed processing engine, real-time execution and actual C++ Catenae integration |
| III: Visual Audio Programming | A language | Tauri-based structural audio editor and workbench |
| IV: The Audio Compiler | A program | In-memory compilation of actual Catenae compositions using Clang and LLVM ORC; live kernel replacement |

## Read the book

Start with the [reading guide and source map](book/README.md).
The [PDF workflow](https://github.com/tap/rust-for-audio/actions/workflows/reader.yml?query=branch%3Amain+event%3Apush)
attaches **Four-volumes.pdf** on successful builds of the collection.
Use the draft PR run for changes still under review. Signed-in downloads
expire after 30 days. [Build the PDF and HTML](book/README.md#build-the-readers)
from a clean source revision to keep a local copy.

| Start | Project | What you can test offline |
|---|---|---|
| [Volume I](foundations/README.md) | Glass Harbor | A complete synthesizer render and a second ending |
| [Volume II](book/volume-2/src/01.md) | Relay | Typed and runtime processing, queue behavior and a C++ bridge exercise |
| [Volume III](book/volume-3/src/01.md) | Fold | A graphical score editor with a headless model and [Tauri host lab](book/desktop/README.md) |
| [Volume IV](book/volume-4/src/01.md) | Audio compiler | Bounded instruction plans, differential execution, failed edits and retirement |

The [full render](book/edition/tour.md) compares the projects on the same
music. Live device qualification, native Catenae export, generated kernel
execution and tagged releases remain open. The deliverables in the first
table describe the intended destination.

## Read the current Rust lessons

**[Download the Volume I trial reader](https://github.com/tap/rust-for-audio/actions/workflows/reader.yml?query=branch%3Amain+event%3Apush)**.
Sign in to GitHub, open the latest successful run and select
**Rust-for-Audio.pdf** under **Artifacts**. Each draft includes the
lesson text below and links to its source files and worked answers.
[Build it locally](tools/READER.md) if the download has expired.

Follow one Cargo project through all 26 lessons of the Volume I draft.
Start with an empty directory and finish by rendering *Glass Harbor*,
a 19.8-second piece for an offline synthesizer.

1. [I.01–04 · Setup, samples and gain](foundations/README.md)
2. [I.05–08 · PCM counts, WAV rendering and buffers](foundations/FRAMES.md)
3. [I.09–12 · Ownership, borrowing, slices and lifetimes](foundations/BORROWS.md)
4. [I.13–16 · Oscillator state, note events, file errors and closures](foundations/STATE.md)
5. [I.17–20 · Iteration, stage traits, generic runners and typed ports](foundations/STAGES.md)
6. [I.21–23 · Fixed delays, dynamic racks and shared controls](foundations/EFFECTS.md)
7. [I.24–25 · A reusable DSP library, tests and plots](foundations/LIBRARY.md)
8. [I.26 · Glass Harbor, an offline synthesizer](foundations/CAPSTONE.md)

The [two-page gain sample](book/volume-1/src/gain.md) tests the publishing
process separately. The [local build](tools/README.md#replay) produces
`target/f08/gain.pdf`. The reading draft and this sample are separate.

## Project plan

Read the [charter](docs/CHARTER.md), [curriculum](docs/CURRICULUM.md), [pedagogy](docs/PEDAGOGY.md), [architecture](docs/ARCHITECTURE.md), [verification policy](docs/VERIFICATION.md), [style guide](docs/STYLE_GUIDE.md), [roadmap](docs/ROADMAP.md) and [feasibility plan](docs/FEASIBILITY.md). Review using the [audit protocol](docs/audits/PROTOCOL.md). See [decisions](docs/decisions/README.md) and [Codex bootstrap](docs/CODEX_BOOTSTRAP.md).

The existing condensed tutorial was a proof of concept, not a verified manuscript. This RFC proposes its replacement; it does not claim working examples or integrations.

Starting the M2 reader trial? See [pilot setup for macOS, Windows via WSL and Linux](docs/PILOT_SETUP.md).

## Review status

The [audit register](docs/audits/AUDIT_REGISTER.md) tracks the nine reviews and proposed revisions. The [roadmap](docs/ROADMAP.md#dependencies-and-scope) defines which evidence each milestone needs. The owner decides whether to accept the baseline. Implementation and feasibility experiments require separate authorization.

## Status and licensing

Public development is intentional to control CI expenses and support reproducibility. Licensing has not yet been approved. Public visibility is not a license grant. Do not redistribute dependency source or accept substantial external contributions until licensing and contribution policies are resolved. In particular, confirm Catenae permissions with the owner before vendoring or distributing any of its source or binaries.

The owner approves changes through review. Do not merge this foundation RFC automatically.
