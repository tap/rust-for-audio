# F02 · Two independent delay histories across a C ABI

This local experiment for II.14–16 tests one actual Catenae chain through C++ and Rust, on one thread. See the [F01 rights matrix](../f01/README.md) and [F02 criteria](../../docs/FEASIBILITY.md#f02--native-bridge). R3, R7, V02, V04, V08, V09 and V13 apply within that scope. No new rights, hosted native build, export, supported SDK or live claim.

The [confined stop and restart follow-up](RESTART.md) uses the same local replay in ordinary and sanitizer modes.

## Replay

Only authorized investigators with the separate F01 clone and trusted local tools may run this offline. Use Debian 13 x86-64 with the [F01 tool versions](../f01/README.md#run-record-and-v17-inventory), GNU ar from binutils and Rust 1.88.0 (rustup, rustfmt) for x86_64-unknown-linux-gnu. From the repo root in Bash run the following. Keep logs and products private.

```bash
bash -n tests/f02/run.sh
rustfmt +1.88.0 --edition 2024 --check tests/f02/owner.rs
bash tests/f02/run.sh ../catenae-f01
```

The [runner](run.sh) rechecks pin `d98523026da5c09570cbcccb02450ed704ae1dd9` and F01 archive SHA-256. It uses a fresh private directory, the generated audit headers, the trapping handler and C++17 with strict F01 arithmetic flags. These two stages only require templates and the handler. No separately compiled core object or installed Catenae library is linked. The direct program and bridge share graph configuration and headers. Rust independently predicts the samples, links a static archive and the C++ runtime, and owns the only API into the bridge. No Cargo or network dependencies. The runner checks missing linkage and both forbidden thread traits. It also rebuilds an altered quarter-gain bridge that must fail the Rust assertion.

## Contract for [bridge.cpp](bridge.cpp) and [owner.rs](owner.rs)

Both sides are built together with the system C calling convention. Private symbols carry no descriptor or exposed aggregate. C++ int and Rust i32 are 32 bits, size_t and usize 64 bits on this target. A pointer identifies one live C++ object. Rust treats it as opaque data and never dereferences it. Matching toolchains and prototypes are prerequisites. The harness exposes no dynamic ABI or arbitrary caller input. Fault selectors and counters are test-only.

| Entry | Caller and ownership | Result and failure |
|---|---|---|
| f02_create | Called on the owning thread. One allocation contains graph and value-initialized, naturally aligned state and workspace. C++ initializes workspace once and resets state before handing off. | Non-null transfers sole ownership. Null transfers nothing. Fault 1 throws before allocation. Fault 2 throws after initialization and the local unique owner destroys the object. |
| f02_process | Exclusive live owner. One mono 48 kHz input and one disjoint writable output, both initialized, non-null, aligned to four bytes and valid through return. One binary32 value per frame. Equal lengths 1–64, at most 256 bytes per span. No retained views. | Status 0 writes exactly that many frames. Rust zeroes the provided output and rejects wrong sizes, nonfinite samples and magnitudes above one before FFI. A late native exception silences output and returns 2. Never reuse a failed owner. |
| f02_reset | Exclusive live healthy owner. No outstanding calls. Reset state while retaining workspace. No scratch clearing guarantee. | Zero on success. Injected late reset failure gives 2 and quarantines the handle. |
| f02_destroy | Once on the creating thread, including cancellation, error and shutdown. C++ delete matches new. No usable pointer survives. | Zero on success. Fault after destruction reports 2 and increments the cleanup counter. Drop never retries. A throwing destructor is outside the contract. |
| f02_count | Calling thread only. Read initialized, destroyed, process or cleanup error totals with selectors 0–3. | Test instrumentation returns a scalar. No pointer or borrowed state escapes. |

A null handle is rejected with status 1 by the three operations requiring it. Raw entry points cannot validate arbitrary pointer provenance or capacity. They rely on the private Rust boundary. Safe Rust supplies initialized disjoint slices and exclusive receiver access. A private Rust module keeps the raw pointer and foreign functions out of the harness. The owning token uses NonNull without Send or Sync implementations. Moves within the thread preserve the C++ allocation address. No callback into Rust or unwind crosses the boundary. A Catenae contract violation can trap the process. Checked rejection and exceptions cover only the stated cases. Synthetic faults exercise cleanup after construction and after deletion, without provoking undefined behavior.

## Predictions and observed replay

Host impulse x at zero yields [0, 0, x/2]. Reset after excitation yields silence. With +½ and −¼, A and B give +¼ and −⅛ at frame two. The direct C++ controls use one-frame calls. Rust checks isolated three-frame calls, interleaves the owners, then independently resets or destroys B between A's excitation and response. Routing both streams through a single valid owner exposes A's response early. Shape rejection must leave native counters unchanged. Late error must silence all samples and forbid further calls. Actual owner transfer and sharing must each fail compilation with E0277. Plain sample data must satisfy both bounds.

2026-12-21 UTC. All commands passed locally. Direct and Rust predictions matched exactly, including fresh history after reset. Observed 13 completed initializations, 13 destructions and 23 processing calls. Both trait failures, the missing link and the relinked wrong gain were detected. Private run SHA-256 for the direct executable was `edd8676759300a6a7badfc51657b506089d56647e012ad6f2df82ef0b85c38ce` and for the Rust caller `4ba16944ec82947fcc807d2d243af72e0a26e3126f1802553910618885fb2d0b`.

F05 is required before any threaded use. The original replay did not cover sanitizers, Miri, migration, callbacks, real-time use, distribution or portability. See the independent [native review](bridge-native.md) and [Rust review](bridge-rust.md) for the two inspected revisions. They cover the code through `f5ef0dc`. This record clarifies the workspace reset boundary identified by the native reviewer. Owner adjudication remains open.

## Follow-up · V09 native sanitizers

**Question.** Do the same F02 predictions and failure checks hold with GCC AddressSanitizer (ASan), including leak detection, and UndefinedBehaviorSanitizer (UBSan) enabled on the C++ code? The earlier reviews and ordinary replay above predate this follow-up. See the [review follow-up](#aud-f02-san-01--distinguish-the-wrong-gain-from-an-unrelated-panic) below.

Use the same authorized offline setup, pin, verified archive and private temporary storage as above. Keep all diagnostics, logs, objects and executables local. From the project root, run the three ordinary replay commands above, then run the following in Bash. A host that cannot run leak detection cannot complete this check.

```bash
bash tests/f02/run.sh --sanitize ../catenae-f01
```

The [runner](run.sh) keeps the ordinary arithmetic and audit settings. It adds [GCC instrumentation](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Instrumentation-Options.html) with `-fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all`. Both sanitizers halt on error. ASan uses `detect_leaks=1`.

- **Direct.** GCC compiles the C++ control and bridge in one translation unit with `DIRECT_CONTROL`, including the instantiated Catenae templates. The control calls the graph directly.
- **Rust caller.** GCC recompiles the bridge without the control. The archive contains this object and the trap handler. Rust links it with `-l asan -l ubsan -l stdc++` and calls the actual C ABI. The generated handler is compiled with the same flags in both builds. No trap is intentionally triggered.
- **Checks.** For each executable, GNU readelf must find `libasan.so.8` first among required libraries and `libubsan.so.1` present. GNU nm must find imports for ASan reports and UBSan handlers. These are binary-level checks. They cannot establish instrumentation of every access. Both programs must exit successfully with the expected result line and empty standard error. The separately rebuilt quarter-gain control must fail the isolated impulse comparison at the predicted sample with exit 101 and no sanitizer report.

Stable Rust, its standard library and prebuilt system libraries were not rebuilt with instrumentation. In particular, ASan cannot establish bounds for every Rust stack buffer accessed from C++. No Miri run for this foreign execution, race check, timing measurement, other target or other F01 form. Passing these paths cannot prove memory safety or replace independent contract review. The owner remains thread-confined. F05, approval and distribution gates are unchanged.

### Initial local record

2026-12-21 UTC, baseline `439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c` plus the runner identified below. Same deterministic inputs and predictions as above. Debian 13 x86-64, Linux 6.18.64, F01 tool inventory including Python 3.12.14, GCC 14.2.0 targeting `x86_64-linux-gnu`, binutils 2.44-3 and glibc 2.41-12+deb13u4. Rust 1.88.0 (`6b00bc3880198600130e1cf62b8f8a93494488cc`, LLVM 20.1.5, edition 2024, `x86_64-unknown-linux-gnu`), rustfmt 1.8.0-stable. Additional local runtime packages libasan8 and libubsan1 14.2.0-19. See the Debian copyright files for these packages under `/usr/share/doc`. No additional Cargo dependencies.

The first sandboxed sanitized direct run exited 1. An empty C++ program compiled with both sanitizers also exited 1 with a fatal LeakSanitizer error in the sandbox and passed outside it. The full sanitized replay ran locally outside that sandbox with leak detection still enabled.

Bash syntax, rustfmt and the ordinary replay passed. Both ordinary executable hashes matched the earlier record. The sanitized direct run matched both impulse and reset predictions. The sanitized bridge run matched peer and fault predictions, including 13 initializations, 13 destructions and 23 calls. Both exited zero with empty standard error. Both modes detected forbidden traits, missing linkage and an assertion after the quarter-gain change. The initial runner did not establish which assertion fired. These controls exercise the oracle without deliberately invoking undefined behavior.

Two more controls checked the runner.

- `CI=true bash tests/f02/run.sh --sanitize ../catenae-f01` stopped at the local-use guard (2). `bash tests/f02/run.sh --sanitize .` rejected the wrong HEAD (1).
- In two private copies of the runner beside the same fixture sources, insert `-fno-sanitize=address -Wl,--no-as-needed -lasan -lubsan` or `-fno-sanitize=undefined -Wl,--no-as-needed -lasan -lubsan` immediately before `-DDIRECT_CONTROL` and replay with Bash tracing kept private. Each still linked both runtimes. Both exited 1 at the respective missing report or handler import, before running the control.

SHA-256 for this run only. Temporary paths refer to the private build directory removed on exit.

| Input or sanitized output | SHA-256 |
|---|---|
| run.sh | `103ebadd27d460a7ef34cbbfd25ad95b914a3190c44286c0c2413e01bac9bcd9` |
| libasan.so.8 | `f5c57422d80671ced6cffe350f92c8ab9bec23fda9b155658aac630d2bc2a240` |
| libubsan.so.1 | `c3912c88d4d1d3772d44c2a77fcda85ebf2790e6efc3602f9489a4e23f4899e2` |
| bridge.cpp | `601cd7a2ff5213fac13c7a472a9fae4e33a3b65101b2162da5fd76d2f8382219` |
| owner.rs | `45e328381aaa50b78dfef19d208d86ea8cda342114397638e2b9240306e3959a` |
| direct | `c72e82a4e694a5c2d0e7508b925dffef3c01d6a2e4f19941d60b5f6da6f99149` |
| caller | `220dd750fed8c84ccb441b94c43d1cca89a4cf8cbf83f357d481f19df2b06e4e` |
| bridge.o | `5202b84e8bca43e78f82c566fdd96c8473eaf540d33351f6da47edb46e75dd29` |
| trap.o | `2821eeca04d82d29d4a5e0c92270c2825543f6ad59a82d6f7f70ee18af652448` |
| libf02.a | `551c4caceea8592a6ac848ea24603194c2211196a620e857bc34bccfa9980ea6` |
| wrong | `7da6df4c8ad8f244bad30f684b34de57e7a824e0390512541f2197d410135c75` |

### AUD-F02-SAN-01 · Distinguish the wrong gain from an unrelated panic

At `0106bddb835a85cba59c61dd3d0128e9a4a5ce05`, exit 101 and a generic equality failure could give false credit. The revised runner checks the location and both arrays under the pinned Rust 1.88.0 diagnostic format. Recheck these locations when editing [owner.rs](owner.rs).

- For the first isolated +½ impulse, a quarter gain followed by a two-frame delay produces [0, 0, ⅛]. The half-gain prediction is [0, 0, ¼]. Require that exact mismatch at owner.rs line 106, column 5.
- Keep the same changed native archive. In the disposable Rust copy, change the initial count expectation to [1, 0, 0] and rebuild. Require [0, 0, 0] against [1, 0, 0] at line 170, column 5, before any impulse. The same gain matcher must reject this panic.

2026-12-21 UTC, same inputs, tools and commands as above, GNU sed 4.9 for the private edit. Bash syntax and rustfmt passed. Both ordinary and sanitized replays passed, including both status-101 controls. Only the sample mismatch qualified as gain evidence. No sanitizer report appeared. The sanitized replay again ran locally outside the sandbox. All previously recorded executable and object hashes matched. The revised runner and additional controls have these SHA-256 values. See the [independent re-review](../../docs/audits/experiments/sanitizers.md).

| File | SHA-256 |
|---|---|
| run.sh | `f4d5ba62ccacb3be6879ef836b2c0ca996546a2cdd4a667b81ee2793f7822687` |
| normal wrong | `020bc6e44848bb843d5ea870dc83a16007a0df499181e557daabd85196ce08c3` |
| normal unrelated | `0965558f8030f38042759bb4677ebdecfe0835de905f51037b94988ebdd111e2` |
| sanitized unrelated | `6b501e6371510db79b94ae8dbbb7d02009c78949d83c47bb8fed3b32bcb8655c` |
