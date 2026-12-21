# Architecture — RFC proposal

Requirements R3–R5 define trajectory, not settled implementation detail. See FEASIBILITY and ADRs; do not treat conceptual signatures as actual Catenae APIs.

## Evolution

I: offline sample processors, oscillators, WAV, type contracts and tests.
II: Rust stage contracts and static chains, dynamic/reference execution, real-time host, actual Catenae C++ boundary.
III: editor, canonical recursive semantic model, validation, execution plan and control/telemetry.
IV: add optimized in-memory native compilation as a backend, rather than rewriting the UI or reference engine.

## Source of truth

A structural AST preserves composition, stable node identity, parameters and schema version. Separate presentation (positions, selection, zoom) from semantics. Maintain round-trip tests for text and persisted AST; lowered IR is not necessarily reversible. Derive railroad diagrams from an authoritative grammar once pinned. The user's earlier conceptual grammar (hypothesis pending source audit):

```text
stage ::= primitive
        | stage "|" stage
        | "with_block<" N ">(" stage ")"
        | "steady<" stage ">"
        | "parallel<" stage "," stage [ "," align ] ">"
        | "oversample<" factor "," stage ">"
        | "planar_section<" primitive { "," primitive } ">"
```

A chain is a stage and proceeds left-to-right. Steady and parallel are stages too. Planar denotes non-interleaved layout; interleaved is default in the conceptual model. Audit actual Catenae source/docs for exact constraints, channel routing, alignment, rate and state semantics. Parallel must not be silently interpreted as dry/wet fan-out/mix; no unsupported cycles or implicit conversions. Flatten associativity only if behavior, state and numerical contract permit.

Port descriptors include sample type, channels, layout, frames/block policy, rate ratio and latency. Configuration, mutable state and workspace are distinct. Type-check compositions; reject incompatible ports or require explicit adapters; distinguish structural parameters (recompile) from runtime modulated values (no recompile). Stable IDs only preserve state when type, layout, parameters, rate and state schema are compatible.

## Runtime boundaries

```mermaid
flowchart TD
  UI[Tauri frontend] -->|validated commands| APP[Rust application / AST]
  APP --> VALID[Validator and scheduling]
  VALID --> REF[Reference preparation]
  VALID --> COMP[Compiler worker]
  REF --> PUB[Prepared kernel publication]
  COMP --> PUB
  PUB --> RT[Audio callback]
  RT -->|bounded telemetry| TELE[Control-side snapshots]
  TELE --> UI
  RT -->|retirement acknowledgement| RET[Worker reclamation]
```

Tauri commands never call the real-time processing function directly. Audio owns its active processing state and bounded scratch. No IPC, logging, locks, allocation/free, filesystem, device negotiation, JIT compilation, lazy materialization or destructor cascades in callback. Bounded command/telemetry queues with explicit overflow/coalescing policies; parameter smoothing and sample-offset event rules. CPAL is a proposed host. Device format negotiation, callbacks of unexpected block lengths and underruns must have explicit contracts. Renderer uses decimated snapshots; FFT and UI drawing run off callback.

## Backends

1. Reference interpreter: simple deterministic implementation and oracle, not performance claim.
2. Native Rust typed Stage/Chain: education and static execution; can model port contracts via associated types/const generics.
3. Actual Catenae: compiled C++ behind narrow versioned C ABI, opaque handle, explicit reset/process/destroy, fixed declared buffer contract, no exception crossing. Rust wrapper ties ownership and borrowing to lifetime. No unsafe Send/Sync without proof.
4. JIT A: canonical AST → whitelisted deterministic C++ generation → Clang frontend with virtual/in-memory source → LLVM module → optimization → ORC materialization and symbol lookup → typed native function pointer and prepared state. No temporary shared library on the JIT execution path; document any dependency reads/caching. Resolve symbols explicitly; generated source is not arbitrary user C++. Pin compatible LLVM/Clang and target ABI. If unavailable, fail visibly or run reference backend.
5. JIT B (optional): domain IR with explicit state, scheduling, scratch lifetimes, rate conversion and latency; lower to LLVM IR, reuse verified primitives where license and ABI allow. Compare with actual Catenae before calling equivalent. MLIR optional, not prerequisite.

## Kernel ABI and live changes

Propose ABI descriptor with version, process/reset functions, buffer length/layout/rate, state/workspace sizes and alignments, numerical mode, stable node mapping and immutable code-owner token. Validate all before publication. Allocate/init outside RT; materialize all required symbols and exercise kernel offline. Publish with bounded handoff at a block boundary and revision check; stale compiler jobs cannot replace newer graphs. Audio acknowledges retirement; worker drops state and unloads code only after last execution and pending transitions complete. Plan for backpressure and shutdown. No atomic pointer swap alone as proof of reclamation.

Compatible state migration may require a bounded copy at a known boundary; never read live mutable state concurrently. Otherwise reset deliberately or crossfade prepared kernels with aligned latencies and measured headroom; if double processing is too costly, use explicit stop/restart or bounded transition. Compilation failure leaves old graph active and reports diagnostics. Distinguish edited and audible revisions. Strict floating-point mode defaults; optimization only with documented conditions and differential tests.

## Threat model / constraints

Public project and local trusted graph author are baseline; treat file data and IPC as untrusted inputs. Limit graph size/depth, parameter ranges, compile work, symbols and resource budgets. No arbitrary code imports, shell escapes or network from generated code. JIT is native execution, not a sandbox; restrict executable-memory policy (W^X where supported), platform entitlements and library search paths. Unsafe, FFI and JIT require safety audit. Packaging and platform support remain hypotheses; do not promise mobile or hardened platform compatibility.
