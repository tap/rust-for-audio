# Verification and publishing — draft

Principle: the compiler and deterministic tools supply evidence; language models review but cannot certify correctness by agreeing. No executable listing copied by hand into book. Every example points to real source and expected results. Pin Rust, Cargo.lock, native toolchain/LLVM/Clang, Catenae commit and dependency lockfiles; record host/target, build flags and fixture seeds. No external tool/version is confirmed by this RFC.

## Source-to-book

Propose mdBook with a book.toml and SUMMARY per volume; chapter paths reference anchored real source (mdBook include syntax). Test the whole source crate, not just displayed fragments; validate anchor uniqueness, inclusion, and that every listing has an explicit class. Use rustdoc doctests and mdBook test for appropriate standalone examples with correct dependencies/edition. For compile-fail fixtures use rustdoc compile_fail for failure and trybuild or rustc diagnostic-ID assertions for intended cause, pinned toolchain and no unrelated missing imports. Never assume an error annotation alone checks the exact diagnostic. Store expected outputs or tolerant assertions separately; use generated WAV/plots with reproducible script, seed and units. Solutions are code-tested, not prose only. Publish HTML (proposed Pages), PDF from generated book via evaluated print/export tooling; EPUB optional. Verify links, anchors, code wrapping, fonts, alt text, images and page breaks; inspect released artifacts. Release tag maps to source and tests.

## Check matrix

| ID | Evidence | Method |
|---|---|---|
| V01 | Formatting | cargo fmt --all -- --check |
| V02 | Type-check | cargo check --workspace --all-targets --locked (supported feature sets) |
| V03 | Lint | cargo clippy --workspace --all-targets --locked -- -D warnings; justified scoped exceptions |
| V04 | Runtime | cargo test --workspace --locked and explicit integration targets; debug and selected release |
| V05 | Doc/listings | cargo test --doc; mdbook test per appropriate book; include checker |
| V06 | Expected failure | trybuild/compile_fail and intended diagnostic evidence |
| V07 | Property tests | Proptest, deterministic recorded seeds, shrink failures |
| V08 | DSP numerics | Analytical and independent NumPy/SciPy references; impulse, step, silence, frequency/phase, stereo isolation, reset, tail, latency, valid partitioning |
| V09 | Safety | Miri on compatible Rust-only code, sanitizer-supported native/FFI builds; manual unsafe contract review |
| V10 | Concurrency | Loom for modeled primitives, stress and shutdown tests; no claim of exhaustive proof outside model |
| V11 | Performance | Criterion or equivalent, target, flags, input, bounds/tail latency, assembly; no arbitrary CI speed gate |
| V12 | RT | Allocation/free detection, deadline/underrun counters, stress on representative hardware, bounded work review |
| V13 | Catenae | Pin revision, compare C++ reference and Rust FFI with same configuration, state, units, reset, memory, latency, channel contract |
| V14 | Compiler | Reference interpreter, static Rust where applicable, actual Catenae and JIT differential tests; randomized valid AST, invalid graphs, cache/revision, retirement |
| V15 | GUI | UI test and IPC validation, schema migration, accessibility, malformed files, round-trip; platform build |
| V16 | Publication | mdbook build, PDF export, artifact/link and visual review |
| V17 | Supply chain | licenses, dependency review, pinned actions, security audit; no secrets in artifacts |

Record for each lesson: requirement/lesson ID, listing paths, test IDs, intended targets/features, commands and results, evidence artifact paths, reviewer, skipped checks/rationale. An example that compiles but fails its numerical spec is not publishable. Clearly distinguish illustrative plots and measured data. Verify C++ and JIT examples only when native toolchain is available; no fake pass via skipping. Test boundary values and nonfinite policy outside RT; tolerances per algorithm using abs+rel or domain units and explicit NaN handling. Compare partitioning only when contract guarantees invariance; account for latency and tails. Set application sample-domain/level and expected tolerances before test; use independently derived expected data, not self-comparison.

## CI proposal

Start cheap: PR checks for docs and core Rust, locked deps/cache by OS/compiler/lock hash, timeouts, cancellation of superseded runs, minimal read permissions, no secrets in fork PRs, pin third-party actions by reviewed commit. Always run a small required gate reporting whether expensive jobs are required; do not accidentally bypass required checks via path filters. Run native and GUI matrix for relevant changes; LLVM builds on relevant PRs and scheduled/release verification; cache pinned binaries where licensed, prefer official packages. Don't skip required expensive checks merely to save minutes; defer feature merge if unavailable. Artifact retention and cache size limits; review runner/storage costs periodically. Hardware timing is separate from hosted CI. Do not imply public CI is unlimited or every runner free.

Initial candidate commands (only after scaffold and tool versions are installed):

```sh
cargo fmt --all -- --check
cargo check --workspace --all-targets --locked
cargo clippy --workspace --all-targets --locked -- -D warnings
cargo test --workspace --locked
cargo test --workspace --doc --locked
mdbook test book/volume-1
mdbook build book/volume-1
```

Feature/target-specific matrices for CPAL, Catenae and LLVM will require separate commands and system dependencies. Verify exact commands in the infrastructure pilot. Install branch protection/required checks only with owner approval. Never auto-merge.

## Evidence tiers

Design hypothesis → prototype demonstrated → reviewed/tested on pinned target → release verified. Each chapter states status. Allocation instrumentation, Miri, sanitizers and tests have scope limitations; no claims of exhaustive proof or hard real-time certification. JIT retirement, concurrent access and foreign unwinding require explicit review; compare full state where stable/observable, otherwise continuation outputs.
