# Four-volume curriculum — draft

This supersedes the condensed 18-lesson proof of concept and the earlier 96-chapter outline: the foundational expansion to 26 lessons adds 14 chapters, for a proposed 110 lessons. IDs use volume-local numbering to avoid renumbering later volumes. Exact length and scope are reviewable, not commitments. Within each volume lessons generally depend on preceding lessons; explicit gates mark cross-volume dependencies. Each row specifies a teachable outcome and audio deliverable/evidence. Detailed lesson plans follow pilot review.

## Volume I — Rust & Sound (26 lessons)

Prerequisites: experienced C++ and DSP, no Rust. Capstone: offline, tested synthesizer rendering original music to WAV. R1, R2, R6.

| ID | Language / engineering lesson | Audio lab / evidence |
|---|---|---|
| I.01 | Install rustup, compiler/toolchain, IDE, rust-analyzer; editions | Confirm environment and create project |
| I.02 | Cargo manifest, packages, targets, crates, lockfiles, check/build/run/test, debug/release | Run first sample program |
| I.03 | Anatomy of program: main, use, paths, macros, formatting, inference | Sine sample generator with annotated listing |
| I.04 | let, mut, const, shadowing and scope | Gain calculations and immutable defaults |
| I.05 | f32/f64, integers, usize, casts vs checked conversions, units | PCM conversion and MIDI frequency |
| I.06 | fn, signatures, statements/expressions, tail return, unit | Waveshaper, semicolon failure |
| I.07 | if, loop, while, for, ranges, patterns basics | Tone and envelope; early audible WAV via clearly introduced setup |
| I.08 | tuples, arrays, Vec, indexing and bounds | Fixed and dynamic audio buffers |
| I.09 | ownership, scope, RAII/Drop, moves, Copy vs Clone | Buffer move/copy experiments |
| I.10 | shared and exclusive borrows, dereference, reborrowing | In-place gain; compile-fail aliasing |
| I.11 | slices, length and layout, split_at_mut, indexing | Stereo interleaved vs planar buffers |
| I.12 | lifetime elision, explicit lifetime relations, dangling references | Borrowed audio view and invalid-return fixture |
| I.13 | structs, tuple structs, fields, methods, self/&self/&mut self, newtypes, derive preview | Stateful oscillator, Hertz and SampleRate |
| I.14 | enums, match, if let, destructuring, exhaustiveness | MIDI note events and waveform choices |
| I.15 | Option, Result, ?, panic vs errors, standard error traits preview | WAV reader with failure cases |
| I.16 | closures, capture by borrow/move, Fn traits preview | Modulation and envelope callbacks |
| I.17 | Iterator, IntoIterator, Item, iter/iter_mut/into_iter, lazy adapters | RMS, peak, mix, DC removal; loop comparison |
| I.18 | traits, impl, defaults, derives revisited | Gain and one-pole DSP contract |
| I.19 | generics, bounds, where, monomorphization | Generic stage/filter runner |
| I.20 | associated types, equality bounds, Self | Typed input/output ports |
| I.21 | const generics, arrays, value vs type constraints | Fixed-size delay impulse test |
| I.22 | static vs dynamic dispatch, dyn compatibility | Homogeneous/static vs runtime effects rack |
| I.23 | Box, Rc, Arc, Cell, RefCell, interior mutability, ownership cost | Shared parameters offline; thread caveats |
| I.24 | modules, visibility, pub, crates, workspaces, features | Extract reusable DSP library |
| I.25 | tests, docs, debugging, format/lint, numerical tolerances | DSP verification suite and generated plots |
| I.26 | integrated capstone | Render chord progression with events, envelope, filter, delay; reproduce WAV and tests |

Gate: reader can build, debug, test, explain Rust ownership/borrowing, traits and basic DSP APIs. Audio I/O in I is offline; host concurrency deferred.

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
| II.11 | real-time audio with CPAL | Device negotiation, callback, offline fallback |
| II.12 | SIMD, cache, release code and benchmarking | Inspect assembly and compare throughput |
| II.13 | embedded Rust and no_std | Fixed-storage DSP target exercise |
| II.14 | unsafe Rust, raw pointers, aliasing, ABI, foreign unwinding | Audited C ABI toy stage |
| II.15 | actual Catenae from Rust | Pinned C++ chain through C bridge |
| II.16 | safe wrappers, ownership and Drop | Opaque handle, shape and thread contract |
| II.17 | config/state/workspace separation | Independent streams sharing configuration |
| II.18 | native Rust model vs Catenae, runtime dispatch/reference model | Matching supported semantics; not a claim of port |
| II.19 | numerical and differential testing, benchmarking | Compare impulse/step/partition and latency |
| II.20 | capstone composable audio engine | Offline deterministic baseline plus supported real-time integration |

Gate: pinned Catenae API and permissions resolved for distribution, or explicitly scoped local-only integration; actual C++ tests pass before claiming it works.

## Volume III — Visual Audio Programming (30 lessons)

Prerequisites: II's contracts, reference engine and controlled callback; no web development assumed. Capstone: Tauri structural editor with usable reference/native backend, measured UI telemetry. R4.

| ID | Lesson | Audio lab / evidence |
|---|---|---|
| III.01 | Hello Tauri; webview, Rust host, JS/TS basics and tooling | Original desktop shell |
| III.02 | interactive oscillator; commands, async IPC, serialization | Validate and change frequency |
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
| III.13 | Catenae chains | Left-to-right recursive visualization |
| III.14 | parallel stages and branches | Verified routing, not implicit mix |
| III.15 | block/rate/layout/channel constraints | Port annotations and adapters |
| III.16 | validation and type checking | Precise errors at incompatible joint |
| III.17 | serialization and textual DSL | AST/text round trip |
| III.18 | executable processing plans | Runtime reference backend and stage registry |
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

Gate: representative structural expression round-trips, validates, renders through reference backend and handles editing failure without disrupting active processing. Tauri security and responsiveness reviewed.

## Volume IV — The Audio Compiler (34 lessons)

Prerequisites: III semantic AST and reference execution; II unsafe/FFI and real-time handoff. Compiler expertise not assumed. Capstone: actual Catenae chains compiled and executed in memory with explicit code/state lifetime and differential verification. R5.

| ID | Lesson | Audio lab / evidence |
|---|---|---|
| IV.01 | compiler vs interpreter, phases | Track a gain-chain expression |
| IV.02 | Catenae as DSL and formal language | Pinned grammar and railroad output |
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
| IV.14 | first compiled DSP kernel | Gain function differential test |
| IV.15 | loops, buffers, pointer arithmetic | Bounded block kernel |
| IV.16 | compiling stateful processing | Delay/filter state and reset |
| IV.17 | actual Catenae integration via embedded Clang | Generate and instantiate C++ chain in memory |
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
| IV.31 | incremental compilation/caching | Cache target/version/semantic keys |
| IV.32 | adaptive specialization (optional) | Evidence-based threshold and fallback |
| IV.33 | JIT debugging and security | Error reporting, limits, unloading, W^X audit |
| IV.34 | final capstone | Edit/validate/compile/execute actual chain, compare reference, recover on error |

Primary path is actual Catenae generated C++ via Clang and ORC. Direct DSP-to-LLVM lowering is an optional comparative path; MLIR optional extension. Feasibility probes precede Volume I architectural commitments.
