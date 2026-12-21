# F02 · Two independent delay histories across a C ABI

This local experiment for II.14–16 tests one actual Catenae chain through C++ and Rust, on one thread. See the [F01 rights matrix](../f01/README.md) and [F02 criteria](../../docs/FEASIBILITY.md#f02--native-bridge). R3, R7, V02, V04, V08, V09 and V13 apply within that scope. No new rights, hosted native build, export, supported SDK or live claim.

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

F05 is required before any threaded use. No migration, callback, real-time, sanitizer, Miri, distribution or portability qualification. See the independent [native review](bridge-native.md) and [Rust review](bridge-rust.md) for the two inspected revisions. They cover the code through `f5ef0dc`. This record clarifies the workspace reset boundary identified by the native reviewer. Owner adjudication remains open.
