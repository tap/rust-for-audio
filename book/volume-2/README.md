# Volume II · Composable Audio Systems

Start at [II.01](src/01.md). **Relay** is the offline reference that
connects the typed stages in Volume I to the editor and compiler. This
draft includes twenty lessons, twenty named Rust probes and six edits
in a separate practice file. The short implementation in
[engine](engine/Cargo.toml) has its own Cargo workspace and lockfile.
No preceding lesson files, third-party crates, Catenae headers,
network, SDK or audio device are required for the core exercises.

## Prepare once

Use an x86-64 Linux GNU machine with a trusted compiler installation.
The [tool preparation guide](../../docs/PILOT_SETUP.md) covers Bash,
Python 3.12, g++ with C++17 support and Rust 1.88.0 under rustup with
rustfmt and Clippy. Also install GNU binutils with ar, nm, readelf and
ld. Complete tool preparation before going offline. Do not start the
earlier pilot. Use a standard unmodified Cargo and linker setup without
custom flags or cross compilation. You will need writable project and
executable temporary storage. The teaching programs run local code.
Review the supplied C++ and Rust foreign contract before II.14.
Use your own trusted practice file. Never accept an unreviewed submission
for compilation.

From a checkout root start II.01 in Bash. Keep the printed working
directory `book/volume-2` for the rest of the volume. If using a
standalone copy of this directory, start inside it and omit the
initial directory change. Paths outside this directory refer to the
full checkout for supplementary experiment records. Files with
[worked answers](answers.md) are for after the attempt.

## Instructor replay

From the checkout root run the following after reading the ABI caveats.

```bash
bash book/volume-2/verify.sh
```

The [runner](lab.py) invokes Cargo with the pinned release and frozen
inputs. Tests run in disposable projects for repairs and in the local
Cargo target directory for the reference. No previous output files are
needed. The [integration suite](engine/tests/listen.rs) uses anchors
`i01` through `i20` in lesson order and sixteen-bit WAV checks use a
separate Python oracle in the runner. The additional compiler fixtures
live in [checks](checks/ports.rs). Each repair is compiled from the
selected source with the same [grader](exercises/grade.rs). Failures
in the supplied practice version are intentional. A learner's separate
copy never participates in the instructor replay. Both the printed
repair commands and this replay compile the submission with default
rustc settings and with `-O`, using the debug library in each case.
Extra II.01 and II.05 controls skip the last mono sample or first
right sample on just one-frame calls, then just longer calls.

| Task | First faulty behavior | Alternative fault | Desired observation |
|---|---|---|---|
| II.01 | Unity | Quarter gain | Signed half gain |
| II.02 | Offset first | Wrong gain | Gain first, then offset |
| II.05 | Clears left | Clears both | Clears right only |
| II.10 | Writes late | Inspects ahead | Applies before addressed frame |
| II.11 | Checks rate alone | Ignores rate | Requires all dimensions |
| II.20 | Clears at split | Skips drain | Keeps both delayed final tags |

## Author replay · 2026-12-23 UTC

Sources at `42676fd3dda7b393fddba5e4417331d66822ff2f`,
book baseline `cf40c1d`. Debian 13 x86_64-unknown-linux-gnu,
rustc 1.88.0 (6b00bc388), Cargo 1.88.0, LLVM 20.1.5, g++ 14.2.0,
binutils 2.44, CPython 3.12.14. See the [Rust notices](https://github.com/rust-lang/rust/blob/1.88.0/COPYRIGHT),
[Python license](https://docs.python.org/3.12/license.html) and system
package notices for GCC, libstdc++, binutils, libc and Bash. No external
code distributed here. Toolchain terms and project permissions are
separate. The lockfile SHA-256 is
`9b697c3664331986b61bcd63a81efa712c77470282845baf835a3e9d9069c0e0`.

- The instructor replay passed. Formatting, all-target Cargo check
  and Clippy with warnings denied passed. Cargo doc tests ran with
  zero examples. All twenty probes passed in debug and release.
  The three practice variants behaved as predicted in the table in
  both default and optimized rustc builds against the debug library.
- II.07 rejected the second duplicate at 4:34 with E0271. II.09
  rejected transfer at 5:20 with E0277. Both repaired fixtures
  compiled. The II.12 assembly had packed and scalar multiply paths.
  Timings vary on the shared host and cannot qualify a callback.
- II.13 linked a static host image without unresolved symbols. A
  planted standard library conflicted with the panic handler. This
  checks a link-only fixture. No board, embedded target, startup or
  whole-program allocator independence claim.
- II.14 observed the missing archive failure, successful g++ and Rust
  callers, then a Rust assertion on the changed native gain. The
  example is a private ABI built together locally. No loader-failure
  injection, Miri, sanitizer or foreign-thread qualification here.
- II.20 matched the four-frame checkpoint. The independent file
  test verified all 950,402 output frames, signed half-count rounding,
  no overwrite and three malformed inputs. A supplemental run on the
  [I.26 original](../../foundations/REPLAY.md#volume-i-replay)
  produced WAV SHA-256
  `8a067a3acca3ba69d211957b530a6cc0fd5846b5d243126a5cb3f9bb32d3e60a`.
  To reproduce, pass the original WAV path and an unused output path
  to the release binary `relay`. No WAV is required for the instructor run.

II.15–17 refer to earlier local [Catenae observations](../../tests/f02/README.md)
under [restricted permissions](../../tests/f01/README.md). No new
Catenae runs, export, device authorization, queue concurrency proof,
admitted live path, human trial or release decision. See the
[roadmap](../../docs/ROADMAP.md) for the separate acceptance gates.
