# Project charter — RFC-0001

Status: draft for owner approval. Date: 2026-12-20.

## Mission

Teach Rust deeply to experienced C++ audio DSP engineers by building one coherent, reproducible audio development environment. The destination is the combination of runtime graphical composition and specialized native processing code, not a clone of any commercial patch editor.

## Decision vocabulary

**R** = requested requirement; **P** = proposal awaiting review; **H** = feasibility hypothesis; **O** = open decision. All items are subject to review; only the owner can approve the baseline. Use stable IDs for traceability.

| ID | Requirement |
|---|---|
| R1 | Assume substantial C++ and DSP knowledge, no Rust experience; teach idiomatic Rust progressively and in depth. |
| R2 | Audio/music-centric examples, audible or measurable exercises, explanations, solutions and evidence-backed verification. |
| R3 | Teach actual Catenae C++ integration and distinguish it from native Rust models. |
| R4 | Build an original graphical front-end using Tauri, preserving recursive stage semantics. |
| R5 | Explore actual Catenae chain compilation in memory through Clang and LLVM ORC, culminating in live native execution. |
| R6 | Four independently useful volumes contributing to one application; provide reproducible source and generated book artifacts. |
| R7 | Public repository; control CI expense; protect secrets; no unapproved licensing or external redistribution. |
| R8 | Establish phase-zero plan, independent adversarial audit, and evidence gates before scaling authorship. |

## Proposed approach

P1: Cargo workspace plus mdBook Markdown, anchored executable sources, generated HTML/PDF (EPUB optional). P2: reference interpreter and differential testing, separate from actual Catenae. P3: Tauri 2 and a TypeScript/Svelte SVG editor; Canvas for plots if measurement supports it. P4: use embedded Clang first, then optionally a Rust-native lowering path to LLVM IR; never imply identical semantics without evidence. P5: use stable lesson IDs, tracked ADRs and test/evidence IDs instead of heavyweight requirements tooling initially.

## Open decisions

O1: book/code licenses and Catenae redistribution/integration permission. Owner decides after review; CC BY 4.0 and MIT/Apache-2.0 are candidates only.
O2: supported platforms, minimum Rust version, pinned toolchains and dependency versions.
O3: precise Catenae grammar, stage semantics, channel/rate/latency contracts and version.
O4: frontend stack besides Tauri; execution strategy, LLVM bindings, packaging and target policies.
O5: scope and release cadence, contribution and governance policy, actual performance budgets.

## Non-goals

Teaching beginner programming or introductory DSP; guaranteeing hard real-time deadlines on general-purpose hosts; arbitrary untrusted C++ or machine code execution; feature parity with commercial software; an exhaustive Catenae rewrite; committing to a page count or all optional technology spikes before evidence.

## Success

Readers can start from an empty editor, understand every new Rust feature, reproduce examples and run their tests. Each volume has an independent capstone. The final workbench can validate a supported recursive expression, compile actual Catenae C++ in memory on supported platforms, publish a verified prepared kernel at a controlled block boundary, and preserve or deliberately transition state. A failed edit preserves the active graph. With no active graph the device stays stopped. Offline reference rendering remains available for supported valid graphs. Switching to live reference execution requires explicit selection and separate admission for that profile. Release claims are tied to evidence; unresolved items are labeled. Each volume includes its own tested starting snapshot and release replay. See the [roadmap](ROADMAP.md) for gates and [F01](FEASIBILITY.md#f01--native-semantics-and-permissions) for access and distribution scope.
