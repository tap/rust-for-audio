# Roadmap and acceptance gates — draft

| Milestone | Work | Acceptance / exit |
|---|---|---|
| M0 foundation | RFC, adversarial reviews, risk register, ADRs | Owner approves charter/curriculum, blocking findings resolved, permissions/licensing path documented. No production code. |
| M0a risk spikes | FEASIBILITY F01–F08 (thin, timeboxed prototypes on separate PRs) | Evidence for actual Catenae ABI/semantics, Clang/ORC in-memory path, RT publication, Tauri host; failures recorded and scope revised. |
| M1 infrastructure | Cargo workspace, mdBook template, test/listing inclusion, inexpensive CI, reproducible publication | Green core checks, expected-failure check, one source-derived listing and generated plot, PDF proof; supported versions/adrs pinned. |
| M2 pilot | I.03, I.09–10, I.18 | Working examples, solutions and independent Rust, DSP and C++-new-to-Rust review; pacing accepted by owner. |
| M3 Volume I | Remaining foundations, synthesizer | All I lessons satisfy style/verification; tagged reproducible HTML/PDF and source samples; capstone runnable offline. |
| M4 Volume II | Composition, memory/contracts, Rust/C++ integration, host | Section gates in curriculum; pinned Catenae tests; RT caveats and measured hardware evidence; reference baseline. |
| M5 Volume III | Original Tauri workbench, structural model, reference plan | Round-trip, compatibility, usable diagnostics, device/offline and session tests, host builds. |
| M6 Volume IV | Compiler, Clang/ORC, live kernels | Actual supported Catenae JIT demonstrated without intermediate shared library; oracle tests; retirement review, failure fallback, target security/packaging caveats. |

No deadlines or page-count commitments; initial target 200–300 pages per earlier volume, 250–350 for IV only as a planning heuristic. Pilot lesson feedback drives actual length.

## Proposed repository layout (created in M1, not yet present)

```text
AGENTS.md
README.md
docs/{CHARTER,CURRICULUM,PEDAGOGY,ARCHITECTURE,VERIFICATION,STYLE_GUIDE,ROADMAP,FEASIBILITY}.md
docs/{audits,decisions}/
book/volume-{1,2,3,4}/{book.toml,src/SUMMARY.md,src/}
examples/     # independent early crates or bins with source anchors
exercises/    # prompts and compile-fail fixtures
solutions/    # tested exercise solutions
crates/{audio-core,audio-dsp,catenae-sys,catenae,audio-graph,audio-ir,audio-jit}/
apps/audio-workbench/
tools/        # reference, listing check, diagrams, publication
tests/        # cross-language/differential fixtures
Cargo.toml
Cargo.lock
rust-toolchain.toml
.github/workflows/
```

Each milestone gets an issue/PR with requirement IDs, acceptance criteria, exact pinned toolchains and evidence. No future directories just to look complete. Reference implementation develops before optimization; spike outcomes may require revisiting earlier ADRs. Release independently by volume with immutable tags, source, artifact provenance and known limitations.

## Initial risk register

| Risk | Impact | Mitigation / gate |
|---|---|---|
| Catenae license/API unclear | Blocks distribution/accuracy | F01/F02 and owner ADR |
| C++ in-memory compilation slow or unavailable | Undercuts IV | F03 benchmark and F04 packaging; fallback interpreter |
| Wrong semantic assumption about parallel/steady | Corrupts composition | F01 pinned semantic audit |
| JIT code freed while in flight | UB/crash | F05 lifetime design / independent safety review |
| Callback overload during graph replacement | Glitches | F05/F06 headroom and controlled transitions |
| Frontend overburdens processing or learner | UI latency / pedagogy failure | F07 and pilot |
| Unverified generated listings | Misleads reader | F08 source-of-truth and compiler checks |
| Scope explosion / maintenance | Project stalls | Independent capstones, small PRs, optional direct LLVM lowering |
| Public CI cost, supply chain | Cost or secret exposure | Minimal permissions, relevant jobs, reviewed pins, no secrets |
