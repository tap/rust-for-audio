# F04 · Target and package preflight

**Generated native execution stays disabled.** One offline Python fixture installed and ran using just the declared interpreter. A synthetic policy check detected incompatible target records and prohibited package content. The native execution and installed F03 gates remain open.

This Phase 0 experiment addresses [F04](../../docs/FEASIBILITY.md#f04--target-and-package), [V14 and V17](../../docs/VERIFICATION.md), R5/R7 and IV.17, IV.20–21 and IV.33. It informs pending ADRs 0006, 0008 and 0009. The hypothesis is that an explicit record of target inputs and imports can identify denials at multiple compilation stages, and that an offline package can exclude local-only material even when hidden in an allowed filename.

See the separate [Linux execution denial experiment](DENIAL.md) for a real kernel refusal under an added test policy.

See the [native target safety review](../../docs/audits/target/REVIEW.md) for the static dependency survey and blockers before the first generated call.

See the [static caller and ownership rehearsal](BINDING.md) for an
ahead-of-time C arithmetic check and a separate symbolic cleanup model.

The [shared data page experiment](SEALS.md) checks whether a retained
writer can change a read-only view after new writes are restricted.

The [two-reader stop experiment](QUIESCENCE.md) checks that finishing one
generation leaves the other reader and its state intact.

## Replay

From the repository root in Bash on Linux with procfs and CPython 3.12.14 on PATH, run the following offline. Only the standard library is used. No dependency installation, device, root access, Catenae checkout or LLVM toolchain is needed. The only writable storage required for the test is a private temporary directory. For isolated replay copy just these two Python files into an empty directory and run the same command there without the path prefix.

```bash
sha256sum tests/f04/{preflight,reference}.py
python -ISB tests/f04/preflight.py
```

Expect four passing tests, 26 original target denials, ten additional generation type denials and the offline result below. An unexpected denial reason, accepted negative control, missing source, mismatched reference or ZIP digest, or failed launch fails the run. Only the reference source and complete ZIP digests are enforced by the package tests. Compare the current preflight script digest manually with the [generation type replay](IDENTITY.md). The table below records the earlier three-test snapshot and supplies the interpreter and optional native input digests for manual comparison. The survey and `sha256sum` commands only report these observations. Restore the original files and recorded environment before retesting. The archive exists only in memory. Temporary installations are removed on exit.

## Target hypothesis and observations

The proposed F03 fixture uses C linkage for a scalar binary32 `process(float)` returning one float. Require the x86_64-unknown-linux-gnu target, System V calling convention, ELF64 little endian, eight-byte pointers and longs, baseline x86-64 features and strict rounding. Treat every actual target as excluded pending review. Keep an active graph unchanged, or stay stopped with offline rendering available. Live continuity is untested here.

On 2026-12-21 UTC, baseline `a5e848755f33fce17c04c23a710ebb4fd911a86e` with the file digests below, Debian 13, Linux 6.18.64, glibc 2.41, the running Python ELF identified little-endian class 2, machine 62. Native pointer and long were eight bytes, pages 4,096 bytes. Every reported CPU flag set included fxsr, sse and sse2. The Rust 1.88.0 host triple and default target features agreed (`rustc -vV`, `rustc --print cfg`). This measures the host only. Check the actual module layout, instructions, calling convention, per-thread floating-point environment and generated code before assigning native credit.

[preflight.py](preflight.py) compares **synthetic** complete traces against a proposed policy. Its matching control grants no authority. Each mutation must fail at the named check.

| Stage | Required evidence and negative controls |
|---|---|
| Target | Reject altered calling convention, fast math, absent SSE2 or widened feature requirements. |
| Dependencies | Exact ordered virtual paths and SHA-256 values for mock frontend, backend, resource, SDK and runtime reads. Reject a missing dependency, shadow header or changed bytes. |
| Binding | Validate both the trace and the sole process definition against the independently requested generation. Reject stale, absent and duplicate owners. Require empty external imports at IR, object and relocation stages. Inject a forbidden helper separately at each stage and omit the last stage. Reject ambient or lazy lookup. |
| Memory | Require explicit permission, writable non-executable emission, read-only executable use and eventual unmapping. Reject denied or unknown permission, simultaneous write and execute, absent execute phase, renewed writes, a writable alias, unknown alias status or pending review. |

Replaying the review findings against `f7be848` showed that generation 6 paired with its own generation 6 definition passed, as did an unknown writable alias. With generation 7 requested, the revised test rejects that coherent stale pair, a stale definition under the correct generation and an incorrect generation with the correct definition. It also requires explicit evidence that no writable alias exists.

In the original preflight no live memory protection change, operating system denial, generated call, materialization, publication or unloading was attempted. An actual review must establish OS and deployment authority, page and alias tracking through cleanup, effective protections and denial before invocation. An observed page size or permission field cannot establish this. The trace checker assumes accurate records. Production needs independently collected evidence from trusted workers and loader instrumentation.

### Static inspection of candidate F03 inputs

Separate optional observation with GNU readelf 2.44 and Debian amd64 LLVM packages `1:19.1.7-3+b1`. Set `root` to the extracted Debian package tree's `usr/lib` directory. Here the Clang files came from the locally staged libclang-cpp19 and libclang-common-19-dev packages. The LLVM library came from the host libllvm19 package. None enter the offline archive.

```bash
clang="$root/x86_64-linux-gnu/libclang-cpp.so.19.1"
llvm=/usr/lib/x86_64-linux-gnu/libLLVM.so.19.1
sha256sum "$clang" "$llvm" "$root/llvm-19/lib/clang/19/include/stddef.h"
readelf -h -d "$clang" "$llvm"
```

Both libraries identified ELF64 little-endian x86-64 and included a `$ORIGIN/../lib` runpath. Clang declares LLVM and runtime dependencies. LLVM also names libffi, libedit, libz3, zlib, zstd and libxml2. These are host library dependencies, separate from the empty generated import list. **No trusted native search root is approved.** Before any native admission, bind canonical files and hashes for the full loader closure and effective compiler resources, macro definitions, flags, SDK and runtime. Audit resolved reads including symlinks and environment overrides. The sampled resource header cannot identify a complete SDK.

## Offline package and exclusions

The synthetic public inventory contains exactly [reference.py](reference.py), an original three-sample gain vector for one channel at half gain. For samples +½, −¼ and zero, expect +¼, −⅛ and zero without state or delay. This checks packaging only. The test builds from a clean staging directory before any local-only plant is needed. It validates the whole stored ZIP against a separately fixed digest before parsing and writes the sole file to a fresh directory. An isolated Python child with empty environment, site loading and bytecode writes disabled must report `offline only, JIT unavailable 0.25 -0.125 0.0` with no stderr. [Python command-line options](https://docs.python.org/3.12/using/cmdline.html) and [ZIP metadata](https://docs.python.org/3.12/library/zipfile.html#zipinfo-objects) describe these controls.

All three tests passed. Installed payload 178 bytes, archive 300 bytes, excluding interpreter and filesystem overhead. All nine exclusions passed. A mock ELF binary, log, HTML page, cache, unknown file and symlink each failed inventory. A synthetic local-only excerpt appended to the allowed script failed the source digest. A one-byte download change and a valid ZIP with an extra member both failed the archive digest before destination creation.

| Observed input or output | SHA-256 |
|---|---|
| preflight.py | `3bebd21e41a94868464933e2b9e9dd5e2c1a1c76d73f3b5e018e8f31b5603107` |
| reference.py | `9061542a28586ace47b471d2a7625fea0d283c379c891b5afaedfa9926b8a1fc` |
| Offline ZIP | `793641b782b30b8a78009ac5b8260401bfc988db222f489a3cef19d09519310c` |
| Host CPython 3.12.14 executable | `fa67443527ed9647f760d807e2a38f26340757123e643c4639cf273ed15d5ea7` |
| libclang-cpp.so.19.1 | `0108c687d2f500d77687984c46c9fad663782603f5c623e3c14224c155b4fd21` |
| libLLVM.so.19.1 | `3523f50f635d2a1ea47518a392451f2854b92823ceaf1345fb806099dd1a3b8a` |
| Resource stddef.h | `b3e62a046ddf28d09eedebe6eb9461cb7060e47cad2c69964b222c4eea10347e` |

**Rights and limits.** Synthetic permissions apply only to this local rehearsal. Project licensing remains open. Python and its standard library are local prerequisites ([PSF terms and additional notices](https://docs.python.org/3.12/license.html)). The inspected Debian LLVM inputs remain external ([LLVM licensing and exceptions](https://llvm.org/docs/DeveloperPolicy.html#licensing)). No Catenae input was used. Follow [F01 permissions by operation](../f01/README.md#rights-by-operation). No grant is inferred for CI, caching, excerpts, logs or source or binary distribution. No release, upload or deployment took place.

The fixture assumes a private stationary staging tree and trusted pins in the test. It cannot authenticate the test itself. Full V17 still needs owner approval, authenticated build records independent of candidate code, verified runtime provenance and transitive notices, and release isolation. Rehearse installed F03 only after its actual pipeline and target policy pass review. No Rust sources, book listings or device path changed. Workspace, publishing, native differential, first-use and hardware checks are outside this experiment.
