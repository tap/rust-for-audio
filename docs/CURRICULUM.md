# Four-volume curriculum — draft

This supersedes the condensed 18-lesson proof of concept and the earlier 96-chapter outline: the foundational expansion to 26 lessons adds 14 chapters, for a proposed 110 lessons. IDs use volume-local numbering to avoid renumbering later volumes. Exact length and scope are reviewable, not commitments. Within each volume lessons generally depend on preceding lessons; explicit gates mark cross-volume dependencies. Each row specifies a teachable outcome and audio deliverable/evidence. Detailed lesson plans follow pilot review.

## Volume I — Rust & Sound (26 lessons)

Prerequisites: experienced C++ and DSP, no Rust. Capstone: offline, tested synthesizer rendering original music to WAV. R1, R2, R6.

| ID | Language / engineering lesson | Audio lab / evidence |
|---|---|---|
| I.01 | Install rustup, compiler/toolchain, IDE, rust-analyzer; editions | Confirm environment and create project |
| I.02 | Cargo manifest, packages, targets, crates, lockfiles, check/build/run/test, debug/release | Run first sample program |
| I.03 | Anatomy of program: main, use, paths, macros, formatting, inference | One annotated sine sample in the terminal |
| I.04 | let, mut, const, shadowing and scope | Gain calculations and immutable defaults |
| I.05 | f32/f64, integers, usize, casts vs checked conversions, units | PCM conversion and MIDI frequency |
| I.06 | fn, signatures, statements/expressions, tail return, unit | Waveshaper, semicolon failure |
| I.07 | if, loop, while, for, ranges, patterns basics | Tone and envelope; early audible WAV via clearly introduced setup |
| I.08 | tuples, arrays, Vec, indexing and bounds | Fixed and dynamic audio buffers |
| I.09 | ownership, scope, RAII/Drop, moves, Copy vs Clone | Buffer move/copy experiments |
| I.10 | shared and exclusive borrows, dereference, reborrowing | In-place gain; compile-fail aliasing |
| I.11 | slices, length and layout, split_at_mut, indexing | Stereo interleaved vs planar buffers |
| I.12 | lifetime elision, explicit lifetime relations, dangling references | Borrowed slice return and invalid-return fixture |
| I.13 | structs, tuple structs, fields, methods, self/&self/&mut self, newtypes, derive preview | Stateful oscillator, Hertz and SampleRate |
| I.14 | enums, match, if let, destructuring, exhaustiveness | MIDI note events and waveform choices |
| I.15 | Option, Result, ?, panic vs errors, standard error traits preview | WAV reader with failure cases |
| I.16 | closures, capture by borrow/move, Fn traits preview | Modulation and envelope callbacks |
| I.17 | Concrete Iterator, IntoIterator and Item preview, iter/iter_mut/into_iter, lazy adapters | RMS, peak, mix, DC removal; loop comparison |
| I.18 | traits, impl, defaults, derives revisited | Gain and one-pole DSP contract |
| I.19 | generics, bounds, where, monomorphization | Generic stage/filter runner |
| I.20 | associated types, equality bounds, Self | Typed ports and constrained I.17 helper |
| I.21 | const generics, arrays, value vs type constraints | Fixed-size delay impulse test |
| I.22 | Box, static vs dynamic dispatch, dyn compatibility | Homogeneous/static vs runtime effects rack |
| I.23 | Rc, Arc, Cell, RefCell, interior mutability, ownership cost | Shared parameters offline; thread caveats |
| I.24 | modules, visibility, pub, crates, workspaces, cfg, default and additive features | Extract reusable DSP library |
| I.25 | tests, docs, debugging, format/lint, numerical tolerances | DSP verification suite and generated plots |
| I.26 | integrated capstone | Render chord progression with events, envelope, filter, delay; reproduce WAV and tests |

Gate: reader can build, debug, test, explain Rust ownership/borrowing, traits and basic DSP APIs. Audio I/O in I is offline; host concurrency deferred.

See the [I.01–18 instructor plan](FOUNDATIONS.md) for the continuous offline project, failure exercises and handoffs between lessons.

### First use map

Follow the rows in order. For each listing and exercise, map every new construct to earlier teaching, a local explanation or supplied machinery with a named revisit. Keep deferred internals out of assessed edits. An unmapped use blocks review.

| Entry | Explain before the task | Supply or defer | Readiness observation |
|---|---|---|---|
| I.01–02 | Introduce the shell, working directory and Cargo creation command at I.01. At I.02 select manifest, binary and test. | Run the generated entry point unchanged until I.03 and supplied assertions until I.25. | Locate the built project and identify which file produced the output. |
| I.03–04 | Explain entry syntax, delimiters, paths, literal suffix, method call and format macro locally. Add bindings at I.04. | Function definitions at I.06, receiver rules at I.13. | Predict one printed value, then change gain. |
| I.05–06 | Show a checked conversion and explain its success/error indicator before contrasting a cast. Teach parameters, return types and expression values. | Supply the result inspector until matching and propagation at I.14–15. | Predict an out-of-range rejection and correct a missing return value. |
| At I.07 | Explain range iteration and a supplied writer's scalar calls, frame count, sample rate, level, output path, finish step and error report. | Supply tested dependency setup and writer. Reopen ownership and receivers at I.09–13 and write the error path at I.15. | Vary duration and gain, verify frames and peak numerically, diagnose a missing output directory. |
| I.08–10 | Explain concrete vector type notation, construction, indexing and method borrowing before use. Track storage and ownership through gain. | Formalize receiver selection at I.13 and generic parameters at I.19. | Predict which buffer can still be read and mutate the original by exclusive borrow. |
| I.11–15 | Return a borrowed slice before introducing a named view. Add fields and receivers before partial moves, then patterns before handling writer failures. | Preview derive expansion's purpose at I.13, revisit the trait at I.18. | Identify the input governing a returned borrow and recover from a write failure. |
| I.16–20 | Trace closure captures and a loop first. At I.17 label Item concretely for a sample vector, then teach traits, generic callers and associated types in order. | Preview callable and iterator trait names only. Defer bounds and associated-type equality to I.19–20. | Predict shared, exclusive and consuming iteration and source reuse. At I.20 test a constrained helper and a rejected item mismatch. |
| I.21–23 | Trace a circular array first. Introduce Box as the exclusive owner of a stage before building a dynamic rack. Compare shared ownership and interior mutability at I.23. | Use supplied trait object construction and single-threaded controls. Defer threaded communication to II.10. | Predict impulse positions, reorder the rack and distinguish a shared knob from a copy. |
| I.24–26 | Extract the filter and delay into a local crate. Read the feature graph, write a tolerance check and inspect an impulse plot before assembling the score. | Use the supplied writer and note scheduler. Keep file I/O and allocation offline. | Explain the first delayed sample, carry state across bars, render a verified WAV and change only the last note. |

## Volume II — Composable Audio Systems (20 lessons)

Prerequisites: I or equivalent Rust foundations. Capstone: tested static/runtime processing engine, C++ Catenae execution and a real-time host proof on supported device. R3.

| ID | Lesson | Audio lab / evidence |
|---|---|---|
| II.01 | stages as types, contracts and state | Define stage and reset semantics |
| II.02 | recursive chains and BitOr, orphan/coherence rules | Chain is a stage, left-to-right |
| II.03 | parallel composition, alignment and channel semantics | Explicit branches and channel isolation |
| II.04 | block adapters and steady execution | Startup, tails, segmentation tests |
| II.05 | interleaved/planar and layout adapters | Complete-frame layout round-trip |
| II.06 | multirate and oversampling | Filtered interpolation/decimation, alias measurement |
| II.07 | compile-time signal flow contracts, associated types, const limits | Invalid composition rejection |
| II.08 | memory layout, allocation, workspace and buffer lifetimes | Measure scratch reuse |
| II.09 | threads, Send and Sync | Transfer DSP state and prove bounds |
| II.10 | atomics, ordering, mailboxes, bounded SPSC ring buffers | Parameter/events delivery and overflow |
| II.11 | real-time audio with a selected host (CPAL proposed) | Device negotiation, callback, offline fallback |
| II.12 | SIMD, cache, release code and benchmarking | Inspect assembly and compare throughput |
| II.13 | embedded Rust and no_std | Fixed-storage DSP target exercise |
| II.14 | unsafe Rust, raw pointers, aliasing, ABI, foreign unwinding | Build, link, load and audit a C ABI toy stage |
| II.15 | actual Catenae from Rust | Pinned C++ chain through C bridge |
| II.16 | safe wrappers, ownership and Drop | Opaque handle, shape and thread contract |
| II.17 | config/state/workspace separation | Isolated streams, sharing only if verified |
| II.18 | native Rust model vs Catenae, runtime dispatch/reference model | Matching supported semantics; not a claim of port |
| II.19 | numerical and differential testing, benchmarking | Compare impulse/step/partition and latency |
| II.20 | capstone composable audio engine | Offline deterministic baseline plus supported real-time integration |

### Native build and ownership

II.01–07 teach model contracts. Attribute a form to Catenae only with F01 evidence for its routing, rate, frame clock, latency, valid partitions and boundary behavior. II.09–13 use explained safe interfaces with supplied queue, device, SIMD and startup internals. Defer unsafe implementation work to II.14. For II.13 use I.24 to inspect feature unification. Record the pinned package, target triple, flags and feature graph for an isolated minimal consumer and a separate host build. Require rejection of a planted standard-library dependency and a linked allocator-free consumer before claiming fixed storage.

II.14 teaches the selected Cargo build mechanism, native compiler and runtime, target matching, header rebuild triggers, library search, link and loader errors. On a clean target run C++ and Rust callers. Omit a required native library, locate the failing phase, restore it and verify that a native edit changes the Rust result. Reuse the recipe in II.15 and IV.13.

Gate for II.15–20 — require authorized pinned C++ tests and the reviewed F02 contract. Explain size, alignment, overlap, retention, initialization, error outputs, unwind containment and cleanup before wrapping each entry. Check isolation across two instances and peer destruction. Before threaded use, connect F02 to F05 with positive and negative transfer/sharing fixtures for the actual owner, including inferred traits. Independently review permissible threads and trace preparation, processing, cancellation, retirement and destruction through shutdown. Confine unproven handles to their permitted thread. Demonstrate the host separately with an admitted backend.

## Volume III — Visual Audio Programming (30 lessons)

Prerequisites: II's contracts, reference engine and controlled callback; no web development assumed. Capstone: Tauri structural editor with usable reference/native backend, measured UI telemetry. R4.

| ID | Lesson | Audio lab / evidence |
|---|---|---|
| III.01 | Hello Tauri; webview, Rust host, JS/TS basics and tooling | Original desktop shell |
| III.02 | interactive oscillator; commands, caller authorization, async IPC, serialization | Validate and change frequency |
| III.03 | UI state, controls and parameter binding | Mixing console and parameter smoothing |
| III.04 | Canvas, decimation and rendering | Oscilloscope with time units |
| III.05 | FFT, windowing, telemetry cadence | Spectrum analyzer with dB reference |
| III.06 | filter designer and complex response | Interactive magnitude/phase plots |
| III.07 | transport, playback, recording and devices | Handle device/error states |
| III.08 | Serde, sessions, schema migration | Preset round-trip |
| III.09 | nodes, ports, identifiers | Semantic AST separate from positions |
| III.10 | graphical structural editor, SVG and event handling | Stage palette and selection |
| III.11 | drag/connect/edit/accessibility | Keyboard and pointer editing |
| III.12 | recursive compositions and hierarchy | Nested stages |
| III.13 | Chain grouping | Visualize both associations and preserve branch order |
| III.14 | parallel stages and branches | Verified routing, not implicit mix |
| III.15 | block/rate/layout/channel constraints | Port annotations and adapters |
| III.16 | validation and type checking | Precise errors at incompatible joint |
| III.17 | serialization and textual DSL | Grouped text subset, parse errors and structural round trip |
| III.18 | executable processing plans | Runtime reference backend and minimal stage registry |
| III.19 | undo/redo and structure transformations | Revisioned graph edits |
| III.20 | live editing without interruption | Prepared plan publication and rollback |
| III.21 | self-describing registry | Primitive metadata and version |
| III.22 | generated parameter inspector | Units, valid ranges and defaults |
| III.23 | configuration/state/workspace visualization | Memory/latency metadata |
| III.24 | probes and measurement points | Bounded graph telemetry |
| III.25 | impulse/frequency response analysis | Offline measurement and plots |
| III.26 | latency and cost analysis | Annotated schedule and measured cost |
| III.27 | generating C++ Catenae expressions | Whitelisted code generation, pinned revision |
| III.28 | generating native Rust expressions | Static known-graph source export |
| III.29 | offline rendering/regression | Session reproducibility and test artifacts |
| III.30 | packaging capstone | Supported-platform build, usable graphical workbench |

### Editor entry

III.01–03 teach the selected package tools, component state, input events, asynchronous replies and one serialized request and error before the first control edit. Explain trusted windows, host authorization, input bounds and rejection without side effects before enabling commands. III.08 extends this to session migration. From III.04 bound snapshot delivery through renderer stalls and mark stale data. From III.11 provide keyboard access to nested branches, named ports, focus recovery, text errors and measurements with units.

Before III.17 define the supported project grammar, grouping, ordered children and session identity rules. Supply a tested bounded parser with explained inputs, errors and fresh-ID policy for text imports. Revisit construction in IV.03–04. Keep the parser, validation, registry and diagnostics usable headlessly. III.18–20 prepare owned reference plans off audio, track draft, accepted and audible revisions and reject stale controls. Preserve the active plan on failed edits.

M5 walkthrough — use only the III starter. Accept and reject a control change, round-trip a nested session and grouped text, reject malformed input, undo and render through the reference engine without IV or JIT libraries. Repeat model fixtures headlessly. Require F01 evidence per exported form and reject unsupported shapes. Repeat this independent build at M6.

## Volume IV — The Audio Compiler (34 lessons)

Prerequisites: III semantic AST and reference execution; II unsafe/FFI and real-time handoff. Compiler expertise not assumed. Capstone: actual Catenae chains compiled and executed in memory with explicit code/state lifetime and differential verification. R5.

| ID | Lesson | Audio lab / evidence |
|---|---|---|
| IV.01 | compiler vs interpreter, phases | Track a gain-chain expression |
| IV.02 | Project DSL and its mapping to Catenae | Versioned grammar and railroad output |
| IV.03 | lexing/parsing | Tokens, spans, malformed input |
| IV.04 | recursive AST | Structural/text equality |
| IV.05 | formal stage semantics | Define observable signals, state, rate/latency |
| IV.06 | type checking and constraint propagation | Reject invalid ports and parameters |
| IV.07 | audio IR | Explicit buffers, state and operations |
| IV.08 | lowering and scheduling | Chain operations in correct order |
| IV.09 | latency, scheduling and buffer lifetimes | Workspace/latency plan validation |
| IV.10 | domain optimization | Fuse only under valid semantics |
| IV.11 | LLVM architecture and target | Modules, passes, data layout |
| IV.12 | LLVM IR and SSA | Scalar gain and verification |
| IV.13 | LLVM Rust bindings / narrow bridge | Pin llvm-sys/Inkwell or C++ wrapper via ADR |
| IV.14 | first offline compiled fixture | Gain function differential test |
| IV.15 | loops, buffers, pointer arithmetic | Bounded block kernel |
| IV.16 | compiling stateful processing | Delay/filter state and reset |
| IV.17 | actual Catenae via embedded Clang | Generate C++ in memory and verify resulting IR |
| IV.18 | function inlining and loop fusion | Compare IR, preserve arithmetic contract |
| IV.19 | SIMD and vectorization | Inspect target and numerical differences |
| IV.20 | target-specific codegen | Target features and ABI checks |
| IV.21 | ORC JIT and symbol materialization | In-memory Clang-to-LLVM-to-native pipeline |
| IV.22 | assembly and profiling | Inspect generated target code |
| IV.23 | kernel ABI | Descriptor, buffer/state/workspace alignment |
| IV.24 | config/state/workspace | Explicit allocations and reset off callback |
| IV.25 | compile-time and runtime parameters | Specialization vs modulation |
| IV.26 | asynchronous compilation | Revisioned jobs and failure recovery |
| IV.27 | bounded publication and retirement | Prove code-owner lifetime |
| IV.28 | live replacement | Block-boundary install and stale results |
| IV.29 | state migration | Compatible/unsupported state transitions |
| IV.30 | glitch-controlled transitions | Crossfade, latency and headroom tests |
| IV.31 | incremental compilation/caching | Audit reuse and invalidation, persistent executable cache disabled |
| IV.32 | adaptive specialization (optional) | Evidence-based threshold and fallback |
| IV.33 | JIT debugging and security re-audit | Error reporting, limits, unloading, W^X audit |
| IV.34 | final capstone | Edit/validate/compile/execute actual chain, compare reference, recover on error |

### Compiler entry

IV.01 starts with a supplied expression, compatible schema, editor snapshot and offline reference result. Reuse III grouping and rejection fixtures in IV.04. IV.07–10 analyze domain plans. IV.11–12 inspect and verify IR only. Direct domain-to-LLVM lowering, MLIR and IV.32 are optional and supply no prerequisites.

IV.13 explains a tested offline harness for precompiled, linked native fixtures. Before the first call validate the approved build and load paths, symbol, target features, calling convention, descriptor, buffer bounds and alignment. Keep the code owner alive through state destruction. Reject mismatches before execution. From a clean IV.13 snapshot, identify that contract and compare gain, block and stateful fixtures with the reference in IV.14–16. Record files, commands and the linked execution path. IV.23–24 generalize the contract for live kernels.

Only IV.17 plus IV.21 exercise the actual Clang and ORC path. Teach the F03/F04 target policy before emission, including controlled inputs, allowed symbols, write-to-execute permissions and eager initialization. Denial prevents invocation and publication. Require forced backend evidence for native credit and separate recovery tests at IV.34. Recheck ownership for real stateful kernels before live replacement.
