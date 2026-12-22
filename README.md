# Rust for the Audio DSP Engineer

**RFC-0001 — Project foundation (draft for review)**

A four-volume technical book and companion software project for experienced C++ and audio DSP engineers who have never developed in Rust.

| Volume | Central idea | Deliverable |
|---|---|---|
| I: Rust & Sound | A signal | Tested Rust DSP foundations and offline synthesizer |
| II: Composable Audio Systems | A composition | Typed processing engine, real-time execution and actual C++ Catenae integration |
| III: Visual Audio Programming | A language | Tauri-based structural audio editor and workbench |
| IV: The Audio Compiler | A program | In-memory compilation of actual Catenae compositions using Clang and LLVM ORC; live kernel replacement |

## Read the current Rust lessons

**[Download the latest reading draft](https://github.com/tap/rust-for-audio/actions/workflows/reader.yml?query=branch%3Amain+event%3Apush)**.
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
