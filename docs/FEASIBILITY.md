# Feasibility experiments

All eight experiments are proposals. Authorize each separately after M0. M1 owns F08 and may run alongside M0a. Start with F01 before making claims about Catenae. F05 and F07 may start with synthetic fixtures. Record the exact hypothesis, scope, source revisions, target, dependencies, commands, sample inputs, expected and actual results, failures, measurements, limitations and decision implications in each PR. A timebox ending with missing evidence leaves the claim open. Narrow the scope or schedule follow-up work.

## F01 — Native semantics and permissions

For each proposed pin, agree on access with the owner before acquisition. Record who may obtain, inspect, build, test in CI, cache, quote, log or redistribute source and binaries. Include generated material, linked dependencies and notices in the V17 inventory. Apply these rules independently to each operation.

| Evidence | Allowed result |
|---|---|
| Unknown or denied | Exclude the affected input or output. Keep the affected native gate pending. Continue with original model examples. |
| Authorized local use only | Document prerequisites and a clean local build for eligible readers. Keep restricted inputs, logs and builds local. Publish only approved evidence. Required hosted checks stay pending if unavailable. |
| Approved distribution | Release only inventoried, approved outputs for the reviewed pin and target after F04 and V17. |

Map each supported primitive and recursive form to pinned source lines and an independently predicted native trace. Cover chains, steady and block adapters, parallel routing and alignment, rate conversion and planar sections. Record sample type, shapes, storage ownership and aliasing, valid schedules, reset, errors, latency clock, local phase, buffering, startup and flush. Reject unrepresentable alignment and invalid shapes before native calls.

Use unequal branch responses, tagged channel impulses, events either side of a block boundary, mixed rates, remainder and continuation. A swapped route or dropped remainder must fail. Compare partitions only where invariant. Otherwise replay each schedule against its own trace. Require a native fixture per claimed form before enabling it in the editor or generator. Label unsupported models and reject their native export.

See the [F01 local experiment](../tests/f01/README.md) for the candidate pin, measured subset, replay and remaining permission gates.

## F02 — Native bridge

Use a pinned stateful chain such as gain and delay if supported. Review each ABI entry independently against the pin. Document buffer lengths and units, alignment, initialization, overlap, retained pointers, ownership and scratch lifetime, partial construction, status and output on failure, panic and exception containment. Record permitted creation, processing, reset and destruction threads. Distinguish transfer from sharing, including automatically inferred traits.

Require clean direct C++ and Rust builds, matching impulse and reset traces, and checked rejection of invalid inputs before unsafe calls. Interleave two handles with the same configuration. In separate trials reset B and destroy B between A’s excitation and continuation. Compare both against isolated native controls and detect deliberately shared delay history. Inject permitted construction and cleanup failures. Require exactly one destruction per initialized handle, no escaping unwind and defined output. Exercise positive and negative trait cases. Confine unproven owners to their permitted threads. Require F05 with actual handles before threaded use.

## F03 — Actual in-memory compilation

Apply the F04 execution policy before the first call and the input limits below before compilation. Use two distinguishable structural specializations of the F01 subset. In forced JIT mode, disable fallback and trace each job from generated virtual C++ through embedded Clang, verified LLVM module, ORC definition, materialization and lookup to the invoked entry. Record includes, resource directories, macros, SDK, runtime, dependency reads, flags and generation. Require zero external compiler invocations and zero generated shared libraries. Compare against independent predictions and direct native execution under V08/V14. Record repeated cold and warm latency distributions, memory and diagnostics.

Remove a required header or entry, deny a helper, simulate stale entry and interpreter substitution, and supply malformed input. Each must fail its strict test even if samples match. Exercise overlapping generations exporting the same name. Reject unresolved or deferred dependencies before publication. Test live recovery separately. If the pipeline fails, preserve reference execution and revisit the supported subset. Direct lowering and MLIR remain optional comparisons after this experiment.

## F04 — Target and package

Before any generated native call, review target ABI, features, compiler and library search roots, permitted symbols, entitlements and code-page transitions. Demonstrate the target’s approved memory protections during emission and execution, including write exclusion during execution. Test denied executable memory and forbidden imports. Never call or publish a rejected kernel. Exclude targets lacking a reviewed policy.

Repeat F03 from an installed package with only declared prerequisites. Record installed size, dependency provenance, digests and rights under V17. With synthetic local-only inputs, require a clean distributable built without them and rejection of a prohibited binary, excerpt or mismatched digest. Report interpreter-only packaging separately. An unsupported target retains its previous admitted graph or stays stopped with offline rendering available.

## F05 — Publication and retirement

Model a bounded handoff with revision checks, explicit ownership and retirement acknowledgements. Stress stale and cancelled jobs, failed preparation, a full acknowledgement queue, a pending crossfade and shutdown with no further callback. Reserve capacity before admission. Exceed the retained count and byte caps and require rejection or controlled stop. Verify quiescence, exactly-once worker cleanup with code unloaded last, and zero callback destruction. Withhold unloading if its safety is unproven.

Exercise a nonzero probe, publish for a fresh start and compare silence through the entire buffered tail with an untouched instance. Compare migration with uninterrupted history. Retaining probe state must fail. Require independent safety review and V09/V10. Repeat with each enabled backend before its first live swap, including the reference editor at M5. For native transfer trace the actual F02 handle across preparation, processing, retirement and shutdown. At M6 repeat with a stateful F03 kernel and a pointer-bearing fixture that must reject unsafe copying. Use a tested stop/restart path if live transition evidence is missing.

## F06 — Real-time admission

Declare backend, graph, device, rate, allowed callback lengths, event and sub-block caps, workload limits, timing budget, observation window and minimum completed transitions before the acceptance run. Model continuous producer refill, late events and stalled consumers. Verify bounded service, ordering, event disposition and absence of waits. Measure the shortest admitted period with maximum combined event, processing, telemetry, migration and transition costs. Include a full retirement queue and a transition rejected for insufficient headroom.

Record callback and transition counts, timing tails and maximum, allocation/free checks, overruns and device underruns where observable. Mark unavailable counters unknown. Reject missing transition samples for a transition claim, wrong profiles and known over-budget traces. Apply V12 to every live backend, including an explicitly selected interpreter. Test cold failure and failed edits with an over-budget fallback. Require the previous admitted output or stopped state, accurate status and a working offline reference. Reduce supported workload or require controlled restart if needed.

## F07 — Structural editor

Use an original Tauri shell with a nested composition. Record the effective packaged permissions and caller, command and resource matrix. Test an allowed call, the same valid call from a denied context and malformed input from the allowed caller. Require zero side effects on denial. At M5 include recording and out-of-scope file requests using test doubles.

Simulate a stalled renderer and reopen the stream at another rate. Double the stall and verify bounded pending bytes and counts, cancellation, recovery age, control delay and zero old-stream data on the new axis. Record CPU, timing and underruns against declared budgets. Repeat under audio load at M5. Reduce cadence or features on failure. M5 also requires V15 and the frontend learner trial.

## Input limits for F03 and F07

Declare limits for bytes and nesting during decoding, schema migration, aggregate rate, frames, scratch, expanded work, queued and concurrent jobs before native work. Test each boundary and one beyond, including arithmetic overflow, nested rate expansion, oversized migration and edit bursts. Record peak allocations and queue depth. Rejected inputs trigger zero compilation and zero graph replacement. Reject unsupported input classes if compilation cost cannot be bounded adequately.

## F08 — Publishing proof at M1

See the [F08 replay and evidence](../tools/README.md) for the single-package experiment, negative controls, permissions and remaining release gates.

Use one pinned project and lockfile, anchored executable, numeric regression, corrected and failing fixtures, a data-derived plot and generated HTML/PDF. Require V01–06, V08 and V16–17 as applicable plus the CI acceptance cases in [verification](VERIFICATION.md). Include swapped anchors, a stale PDF, missing test, wrong error location and broken correction. Record CI time and cache behavior. Review effective permissions and demonstrate a clean release rehearsal with substituted artifact and wrong-revision rejection. Record commit, tool and output digests. Change the exporter if necessary and preserve single-source listings.
