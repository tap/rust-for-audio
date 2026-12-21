# Verification and publishing — draft

These are proposed acceptance tests. No tools, versions, results or permissions are confirmed here. Apply the [feasibility criteria](FEASIBILITY.md) for each relevant F gate and repeat the checks on the actual implementation. A toy demonstration covers only its fixture. Independent reviewers examine the contracts and evidence. Agreement between reviewers cannot establish execution.

For each claim retain requirement, lesson, task/listing and check IDs, exact source revision, input digests, host and target, package, resolved features, profile, flags, tools and lockfiles, starting data and seeds, working directory, commands, expected and observed results, artifact paths and digests, reviewer and limitations. Record inapplicable and skipped checks with reasons. A required skip blocks the claim. Distinguish hypothesis, prototype, reviewed result on a pinned target and verified release.

## Check matrix

Candidate commands assume a future workspace root in Bash. Verify them at M1 and record explicit per-package, feature and target variants as each configuration appears.

| ID | Evidence | Method |
|---|---|---|
| V01 | Formatting | `cargo fmt --all -- --check` |
| V02 | Build coverage | `cargo check --workspace --all-targets --locked` plus independent builds and links below |
| V03 | Lint | `cargo clippy --workspace --all-targets --locked -- -D warnings` with reviewed, scoped exceptions |
| V04 | Behavior | `cargo test --workspace --locked` plus named learner, solution, integration and capstone runs in debug and selected release profiles |
| V05 | Listings | `cargo test --workspace --doc --locked`, per-volume `mdbook test` where applicable and source manifest checks |
| V06 | Diagnostics | Pinned compiler output, teaching span and repaired counterpart |
| V07 | Properties | Generate valid and invalid graphs, preserve seeds and minimized counterexamples |
| V08 | DSP | Independent traces, arithmetic witnesses and algorithm-specific assertions |
| V09 | Safety | Independent unsafe and foreign contract review, Miri for compatible Rust and native sanitizers where supported |
| V10 | Concurrency | Model ordering with Loom where applicable, stress actual owners through shutdown |
| V11 | Performance | Target-specific release benchmarks, flags, stimulus, timing distributions and assembly |
| V12 | Real-time audio | Bounded work review, allocation and free instrumentation, first use and device qualification |
| V13 | Native integration | F01–F02 pinned C++ caller versus Rust bridge, per supported form |
| V14 | Compiler | F03–F06 strict invocation, differential execution, recovery and retirement |
| V15 | Workbench | F07 packaged permissions, model, interaction, accessibility and load tests |
| V16 | Publication | Per-volume `mdbook build`, PDF export, content comparison and visual review |
| V17 | Supply chain | Provenance, rights, dependency and security review, release isolation |

## Independent builds

For V02/V04 use separate clean directories and dependency graphs. Pin Rust and edition, native compiler and linker, Catenae revision, Clang/LLVM, frontend, publishing tools and dependency locks where used. A workspace build can hide dependencies through feature unification.

- At M3–M6 replay each volume on a clean declared target from its tagged release, named starting snapshot and documented prerequisites alone. After dependency setup follow the printed steps offline. Record the first runnable result, capstone tests and matching HTML/PDF tag. Removing required starting data must fail. In IV reproduce a supplied expression on the reference backend before building the compiler.
- For II.13 build the minimal package without default features for the pinned embedded target independently of host tests. Injecting a dependency requiring the standard library must break that build. Require a linked consumer with no allocator before claiming allocator independence.
- For II.14–16 build both callers from documented inputs. Omit a native dependency, identify the failing build phase, restore it and verify that changing the native implementation changes the Rust test outcome.
- At M5 and M6 build and launch the reference editor without JIT libraries. Open, edit, validate and render a nested session. Run the same model fixtures without GUI dependencies. Record dependency and linkage evidence separately for both and for the full M6 build. Replay IV.14–16 from IV.13 prerequisites without optional lowering. Identify the harness and call contract separately from actual Catenae JIT evidence.

## Source to book

**V04–V05.** Maintain a reviewed manifest independent of the manuscript includes. Bind each listing ID to its class, source revision, expected path and unique anchor, surrounding project, target, features, test ID and output assertion. Test the enclosing source. Resolve excerpts from it, label pseudocode and reject hand-copied executable listings. Regenerate measured plots and WAV files from recorded scripts, inputs, units and seeds.

For each modification or transfer prompt, a reviewer must infer success from the prompt and starter alone. Apply identical assertions to the starter, plausible wrong edit and separate solution. Record the distinguishing observation. At M1/F08, M2 and each volume entry, replay the printed steps offline after dependency setup. A wrong gain in the learner target must fail even with a passing solution present. Restore it and require success. In I.10 inspect the original buffer after the call. Use the [lesson criteria](PEDAGOGY.md) for prediction rubrics, prerequisite walkthroughs and relevant noncompiler failures.

**V06.** Match the primary diagnostic category and marked file/span using structured compiler output or a reviewed pinned snapshot. Reject unrelated primary errors. Compile the repaired twin with identical edition, flags, target and dependencies. At F08 retain all outcomes. Accept only the intended failure paired with a passing repair. Reject unexpected success, the same error only in setup or at another statement, an additional unrelated error and a broken repair. A failure annotation alone cannot verify the cause.

**V16.** At F08 and release, build HTML and PDF together from a clean revision. For releases verify the tag resolves to that commit. Compare each extracted listing with its manifest source after documented presentation-only normalization such as removing exporter-inserted wraps. Preserve code whitespace and tokens. Check links, images, text equivalents, fonts, selectable code, wrapping and page breaks on the exported pages. Require a clean pass and listing-specific failures for a swapped valid anchor, missing target test and previous PDF after a source change. Bind both output digests to the build and test record.

## Numerical evidence

**V08/V13/V14.** Derive small expected traces from the input specification and pinned F01 semantics *before* production validation, routing, layout conversion or scheduling. Use analytical results or independent calculations. Record shared components in broader randomized comparisons. For each supported form compare the relevant reference, typed Rust, native, bridge and compiled outputs with those traces. Exclude unsupported forms and reject their export.

- Tag asymmetric channel impulses with distinct frames and amplitudes. Specify initial state, events immediately before and at a block boundary, host-frame latency including mixed-rate alignment or rejection, startup, flush and delayed continuation. A shared channel swap or one-frame delay must fail even if all implementations agree. Compare permitted partitions only for invariant stages. For block-dependent stages require separate predictions per schedule and detect illegal reblocking.
- Include silence, step, frequency and phase response, reset, channel isolation and feedback. Prespecify sample domain, levels, units and absolute plus relative or domain-specific tolerances. Compare observable state or continuation. Record per-mode rounding, contraction, subnormal handling, compiler flags and floating-point environment. Check underflow, NaN and infinity by classification and verify recovery or specified rejection.
- Test operation rules separately. With binary32 nearest-even rounding, rounding the product in `(1 + 2⁻¹³) × (1 − 2⁻¹³) − 1` before subtraction predicts zero. Fusion predicts −2⁻²⁶. Require the permitted result for each mode and inspect generated IR or instructions. A forbidden fusion must fail even when a waveform tolerance accepts both.

## Backend identity and recovery

**V09/V13.** Require independent F02 review against the pin, positive and negative Rust thread-trait fixtures and checked rejections before unsafe calls. Never exercise undefined behavior. Trace two real handles against isolated runs through peer reset and destruction, cancellation and shutdown. Shared delay history must fail. Verify defined failure output, no escaping unwind and exactly one destruction per initialized owner on an allowed thread. Without transfer evidence keep the handle thread-confined.

**V14 forced execution.** Apply F04 target policy before the first generated call. Disable fallback. For two distinguishable structural specializations record chain and configuration, requested revision, generated source and module identity, materialized symbol, code owner, actual backend and observed entry invocation per output. Require zero external compiler calls and generated shared libraries. Overlap generations with identical export names. Missing headers, failed lookup, forbidden or deferred helpers and denied executable memory must prevent invocation and publication. Interpreter or stale-entry substitution must fail even for equal samples.

Compare cold and eligible warm continuations. Change one cache input at a time, including headers, compiler, numerical mode, reduced CPU features, ABI and state layout. Require a miss or rejection before calling incompatible code. A modulation-only change must reuse eligible code and apply the new value. Check job freshness even on hits.

**V10/V14/V15 recovery.** Use distinct gains and known histories. Inject validation and preparation failures, then frontend and link failures where applicable. Assert the requested and audible revisions, backend, failure stage and surviving continuation.

| Sequence | Required observation |
|---|---|
| Cold failure | Remain stopped. Offer offline reference processing for a valid graph. |
| A playing, B fails | A continues unchanged. Attribute the error to B. |
| C replaces A before B returns | Late B success or failure cannot replace C or change its current status. |
| Explicit reference selection | Show the selected backend. Reject live admission outside its qualified profile and retain any active A. |

## Live qualification

**V10/V12/V14.** Apply F05 before any live swap, including III.20. Probe with nonzero input, publish reset state and compare silence through the full buffered tail against a fresh instance. Leaked probe history must fail. Compare supported migration with uninterrupted history. At M6 repeat with stateful JIT A and a pointer-bearing fixture. Reject unsafe migration. Exceed retention caps during a pending transition and stop without another callback. Require bounded bytes and counts, quiescence, exactly-once worker cleanup and code removal last. Withhold unload claims without proof.

**V11–V12.** Separate calibration from a fresh F06 run for each live backend. Predeclare device, build, rate, block profile, minimum duration or callback count, required completed transitions, warm-up, timing overhead, counters, event cap, load, headroom and rejection thresholds. Combine continuous refill, stalled consumers, maximum admitted work and transitions at the shortest admitted period. Record event dispositions, observed block sizes, callback and transition counts, elapsed tails and maximum, overruns and underruns. Mark unavailable counters unknown. Reject mismatched profiles, known over-budget traces and transition claims with no completed transitions. Review first use of every admitted path and require zero callback allocation/free, resolution, materialization or initialization events. Hosted timings cannot qualify hardware or certify deadlines.

## Editor evidence

**V07/V10/V15.** At M5 run these traces on the reference editor. Repeat revision tests with delayed compilation at M6.

- Round-trip both chain groupings and reordered identical siblings under the declared text and session identity rules. Reject unrepresentable forms, duplicate IDs and moves into descendants without changing the accepted plan. Layout changes must preserve semantic revision. Repeat in IV.04.
- Exercise rejected edits, swap, undo, reload, delayed controls in both directions and reordered replies. Require zero wrong-generation, node or parameter writes and a successful current update. Compare audible output with the recovery table.
- Repeat F07 caller and resource-limit tests with packaged permissions, recording and out-of-scope file doubles. Denied calls must produce no file/device operations, jobs or mutations. For F03/F07 test each limit and one beyond, nested rate expansion, overflow, oversized migration and edit bursts. Record peak allocations and queued work. Reject before native compilation or replacement.
- Double a renderer stall under audio load. Check pending count and bytes, recovery age, control delay and underruns against declared budgets. Display no old samples after rate change.
- At M5 and M6 delay a probe frame and its analysis from A across a swap to B without changing stream epoch or rate. Reuse a slot and node ID, switch ports, then deliver results out of order. Verify zero misattributed samples or mixed analysis windows, distinct fade labels and a successful current B update. Repeat with an unchanged port to isolate the generation check.
- Record keyboard and screen-reader navigation into a nested branch, incompatible connection, identification of both ports and reason, repair, undo, restored focus and reading a measurement with units. Require completion without pointer, color cues or playback and the same tree as pointer editing.

## Required CI result

Use a reviewed change-to-job table covering paths, shared pins, workflows, features and targets. Inspect both sides of renames and deletions. Unknown impact requires broad checks or blocks progress. Run the final check on every candidate, even after upstream failure or skip. It must wait for all required results and reconcile trusted job identities, exact candidate commit, input versions, targets and features. A classifier or cache hit cannot supply test evidence.

At M1 simulate a docs-only pass, shared lockfile change selecting all dependents and a complete current pass. Independently remove, skip, cancel, fail or substitute a wrong-target, wrong-input or previous-revision required result. Every such case must block success. Repeat with each real matrix. Record exclusions. Defer affected merges when required native, GUI or LLVM coverage is unavailable. Repeat expensive checks on schedule and for releases. Limit time, retention and cache size, cancel superseded runs and review costs. Owner approval governs branch settings. Never auto-merge.

## Release trust and permissions

**V16–V17.** Treat every unreviewed PR, including same-repository changes, as untrusted. Use disposable isolated runners, minimal read access, no secrets, deployment rights or persisted checkout credentials. Pin actions to reviewed commits. Keep PR caches and artifacts out of trusted builds and deployment. Scope permitted caches by trust domain, platform, toolchain and lock digest.

Rebuild the approved immutable revision in a separate clean environment with verified inputs and no deployment authority. Only a separate deploy job may hold publication rights. It runs no project code and verifies the approved build identity, commit and artifact digests against trusted records. At F08 review effective permissions and data flows. Rehearse without publishing, record commit, tool and output digests and reject PR substitutions, altered bytes and a wrong revision.

Apply the owner-reviewed F01/F04 rights matrix separately to local use, CI, caches, excerpts and source and binary distribution. Inventory build-only and shipped inputs including transitive native libraries and publishing tools, origins, immutable revisions or authenticated digests, notices and approvals. Check archives, linked binaries, pages, diagnostics, logs and caches for restricted material and secrets. Exclude unknown rights and keep local-only outputs local. In a synthetic local-only case require a clean public build without restricted inputs, label unavailable features and reject a planted binary, snippet or mismatched download digest. Only authorized evidence can support a native claim.
