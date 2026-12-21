# Roadmap and acceptance gates — draft

| Milestone | Work | Acceptance / exit |
|---|---|---|
| M0 foundation | Review RFC, audit and proposed dispositions | Independent re-review, owner dispositions per [protocol](audits/PROTOCOL.md), documented permission path and manual baseline approval. |
| M0a risk experiments | Separately authorized [F01–F07](FEASIBILITY.md) | Record pass, failure or missing evidence for each supported scope. Owner reviews scope changes and remaining risks before M3. |
| M1 infrastructure | F08 publishing proof and CI | Pinned core target and toolchain, locked example, verified HTML and PDF, diagnostic and plot, simulated required-job matrix and trusted release rehearsal. |
| M2 pilot | Prepared entry to I.03, I.09–10 and I.18 | Complete the [pilot](PEDAGOGY.md#pilot-evaluation) with runnable bridges and unassisted tasks, solutions and independent Rust, DSP and newcomer reviews. Owner accepts pacing. |
| M3 Volume I | Foundations and offline synthesizer | Replay I.01–18 continuously, verify all lessons and render the capstone offline. |
| M4 Volume II | Engine, host, actual Catenae | F01–02 and V13 for each native claim. F05 for actual owner transfer, F06 for every live profile. Include reference traces and independently reviewed safety evidence. |
| M5 Volume III | Structural editor and reference engine | F07, frontend learner trial, V15, independent headless and editor builds. Require F01 fixtures for verified routing. Gate III.20 live swaps on F05–06, V09–12 and retirement review with the reference engine. |
| M6 Volume IV | Actual Catenae via embedded Clang and ORC | Repeat F03–06 with installed package and real stateful kernel. Require V14, recovery and independent ABI, executable memory, migration and retirement reviews. Repeat the standalone M5 build. |

## Dependencies and scope

After M0, M1 can proceed alongside M0a. Start the native path with F01, then F02, then F03 with the F04 target policy in place. Finish F04 packaging with the demonstrated pipeline. F05–07 can use synthetic fixtures early. Repeat on real backends before extending claims. F08 belongs to M1 alone.

M2 depends on M1 and can test Rust instruction while architectural risks remain open. Before scaling to M3, review M0a evidence and record an owner decision for every failure or untested dependency. Keep affected claims pending or revise their scope explicitly. A reference demonstration cannot satisfy R3 or R5. A stop/restart demonstration leaves seamless replacement pending. Required checks that cannot run block the affected feature.

For **each M3–M6 release**, require [independent replay](PEDAGOGY.md#independent-release-replay) from the volume’s named starting snapshot through its capstone, tested exercises, matched tagged HTML/PDF and V16–17. Record exact dependency and permission requirements including local-only configurations. Missing prerequisites or artifacts fail that release.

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
| Frontend overburdens processing or learner | UI latency / pedagogy failure | F07 stall test and M5 frontend learner trial |
| Unverified generated listings | Misleads reader | F08 source-of-truth and compiler checks |
| Scope explosion / maintenance | Project stalls | Independent capstones, small PRs, optional direct LLVM lowering |
| Public CI cost, supply chain | Cost or secret exposure | M1 required result, isolated PR jobs and V17 release trust |
