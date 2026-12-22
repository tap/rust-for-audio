# F03/F04 · Refuse both generations at JITLink allocation

**R5 · IV.21, IV.26–27, IV.33 · pending ADR 0006 · partial V09/V14.**
Does a lookup for `process` reach the intended object and fail for
the intended reason? On one pinned local host, both lookups reached
our memory manager and both were denied. After each tracker was removed,
lookup reported the symbol absent. The [target audit](../../../docs/audits/target/REVIEW.md)
blockers AUD-TGT-02 and AUD-TGT-03 remain open. Keep the target excluded.

## Replay

Use Bash at the repository root and the [trusted Debian LLVM/Clang
tree](../README.md#replay) at 1:19.1.7-3+b1. LLVM uses Apache-2.0 WITH
LLVM-exception. See the packages’ copyright files for component terms.
No downloads or redistribution. The [object trial](../OBJECTS.md#local-replay)
lists the same host and build tools. This replay also uses GNU sed
4.9-2+deb13u1.

```bash
bash -n tests/f03/refusal/run.sh
bash tests/f03/refusal/run.sh ../llvm19/usr/lib/llvm-19
bash tests/f03/refusal/run.sh
CI=true bash tests/f03/refusal/run.sh ../llvm19/usr/lib/llvm-19
```

Expect exits 0, 0, 2, 2. The last two commands exercise local-use
guards. [run.sh](run.sh) pins the two primary libraries, three input
sources, timeout and prlimit. In a private directory it extracts the
original frontend and inserts one call after all the [object
checks](../OBJECTS.md#what-the-checks-distinguish). Only the two
verified 912-byte x86-64 ELF objects reach ORC. The forbidden helper
stays in the object tests.

GCC builds the C++17 host harness at `-O0 -march=x86-64`. The worker
gets no standard input, a 512 MiB address space limit, 5 CPU seconds,
a 10 second timeout, 8,192 bytes per file and no core dumps. These
limits exclude the build. Trust the checkout, headers, toolchain and
runtime dependencies. This is no sandbox or dependency closure check.

## What establishes refusal

1. [refuse.cpp](refuse.cpp) creates a synchronous [execution session][core]
   with [UnsupportedExecutorProcessControl][epc] and its default in-place
   dispatcher. Two bare JITDylibs each own a tracker and define the same
   export. Both objects enter the [ObjectLinkingLayer][layer] before
   either lookup. Registration must cause zero allocation requests.
2. Look up `process` to the Ready state in one namespace at a time.
   The layer uses only `RefuseAll` as its [JITLink memory manager][manager-api].
   At the allocation request, record the owning JITDylib, graph name
   and 17 bytes of `process`. Require no external symbols. Expect
   multiply then add in g1 and add then multiply in g2. The manager
   returns an error without allocating storage for the graph. It has
   no delegate, in-flight allocation or finalizer.
3. Require exactly one new request, the session report `F03 denied g1`
   or `F03 denied g2` as appropriate, and a `FailedToMaterialize` lookup
   error naming only that JITDylib and symbol. Compare all three
   identity fields. Replacing just the owner, name or body with its
   counterpart must defeat the comparison.
4. Remove that tracker, require it to be defunct and repeat the lookup.
   Only `SymbolsNotFound` for `process` is acceptable. After session
   shutdown require two requests and two reports in total. The manager
   and reporter state outlive the session. This observation relies on
   synchronous dispatch. [Materialization failure][core] can itself
   remove symbols. The final lookup checks absence without identifying
   which operation removed the symbol.

[core]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/Core.h
[epc]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/ExecutorProcessControl.h
[layer]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/ObjectLinkingLayer.h
[manager-api]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/JITLink/JITLinkMemoryManager.h

## Evidence and limits

2026-12-22 UTC, Linux 6.18.64 x86-64 on Debian 13.7. Tested
`bd698c0281cbc55f5e96d5cec7c05e0927d02aff` on
`f5eb158a58bad62dceef9734aa97baa9efcdd30e` with local setup
`source ../pr-reviews/env.sh`. Observed the four expected exit codes.
The worker emitted no diagnostics and the runner printed
`F03 refusal transcript verified`. Its exact worker stdout pin came
from a development run and includes all [source, IR and object
identities](../OBJECTS.md#evidence). Object-only success and repeated g1
transcripts both failed comparison.

| Item | SHA-256 |
|---|---|
| Temporary driver.cpp | `3b80420e561d40b9077a9c6e02529ba70cef2f5fb41fd9febea396cfe2e1ba8b` |
| Temporary host harness | `1d0be51eb1eb9055250c6e00970d62f4be6b6c78cf421c539745132848b2e636` |
| Worker stdout | `2353decb2a449db3b91c62a8e1de55e06e9b6ae74536e8e39abe6a92409636bd` |

An independent static review found a missing isolated name control
in the draft (AUD-TGT-ORC-01) and confirmed its addition in the tested
revision. In separate temporary builds I reused the host driver and
inspector object files with the same flags and worker limits. Replacing
`name == generation` with `!generation.empty()` exited 1 with
`wrong identity accepted`. Changing the manager error prefix alone
to `unrelated failure ` exited 1 with `refusal reason`.

The manager denies storage before relocation or an OS permission
request. There is no generated entry call or publication mechanism.
This run supplies no evidence of executable page protections, aliases,
completed bindings, ABI, arithmetic, actual Catenae compilation, live
replacement, quiescence or successful-code retirement. No syscall
trace, sanitizers or concurrency checks in this synchronous trial.
The unchanged definition-only, book, Rust, hardware and packaging
checks were outside scope. F03/F04 and target admission remain open.
