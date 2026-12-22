# F03 · What if finalization fails after ORC resolves a symbol?

Both `process` lookups reached the memory manager with the expected
relocations. Both failed before returning a Ready symbol. An earlier
resolution can expose an address inside ORC. Resolution alone cannot
authorize a call.

This joins the [allocation refusal](../refusal/README.md) and the
[relocation trial](../relocation/README.md) in a separate fixture.
R5, IV.20–23/26–27/33, V14 and pending ADR 0006 receive partial
evidence. Keep [AUD-TGT-02 and AUD-TGT-03](../../../docs/audits/target/REVIEW.md#admission-blockers)
open. No generated invocation, executable storage or publication.

## Replay

From the checkout root use Bash and the trusted
[Debian LLVM and Clang tree](../README.md#replay) at 1:19.1.7-3+b1.
LLVM uses Apache-2.0 WITH LLVM-exception. Consult package copyright
files for component and tool terms. Keep temporary products private.

```bash
root=../llvm19/usr/lib/llvm-19
bash -n tests/f03/finalization/run.sh
bash tests/f03/finalization/run.sh "$root"
bash tests/f03/finalization/run.sh
CI=1 bash tests/f03/finalization/run.sh "$root"
bash tests/f03/finalization/run.sh "$root" extra
```

Run separately. Expect 0, 0, 2, 2, 2. The [runner](run.sh) checks
the libraries, frontend, emitter, object inspector, earlier relocation
checker, timeout and prlimit against SHA-256 pins. It reuses the
[predictions and validators](../relocation/fixup.cpp) up to the first
test function. Only the two verified 912-byte objects pass the object
checks into this experiment. The negative helper stays out of ORC.

Each worker reads standard input from `/dev/null`, a 512 MiB address-space
limit, 5 CPU seconds, 10 seconds of wall time, 8,192 bytes per regular
file and no core dumps. The build is outside those limits. Trust the
checkout, headers, tools, procfs and runtime libraries. This assumes
stationary local inputs and provides no sandbox. Do not edit files
during a replay.

## Which observation separates loading from readiness?

1. [The harness](deny.cpp) rejects implicit execution on read. It
   installs a custom [ObjectLinkingLayer][orc] in an [execution
   session][core] with an [unsupported executor][epc]. Two bare
   JITDylibs each have a distinct tracker and the same export. Both
   objects must register before either allocation. Look up one at a
   time with synchronous dispatch and required state `Ready`.
2. The [memory manager][memory] checks the requesting JITDylib,
   graph identity, closed local edges and absence of allocation
   actions. `BasicLayout` must describe one 17-byte text segment and
   one eight-byte constant segment. The requested RX and R flags
   describe the target. The manager supplies synthetic address labels
   and ordinary aligned arrays inside the in-flight object. It has no
   target storage, permission switch, delegate or success path.
3. Require the [Linux maps](https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html)
   entry covering each entire array to report `rw-p` at allocation and
   again on entry to finalization. Check the predicate against a
   crossing interval, an executable mode and a shared mode in memory.
   No mapping details are logged. These snapshots cannot rule out
   other aliases or transitions between observations.
4. The plugin checks `notifyLoaded` against the live tracker key and
   JITDylib. At finalization require both working-buffer identities,
   the closed graph and the [predicted signed offsets and full
   images](../relocation/README.md#independent-predictions). JITLink
   applied all four fixups. No manual patch is needed. Reject changed
   generation, entry and pool labels plus one changed displacement
   and one changed constant. Restore the data and recheck.
5. Return an unconditional finalization error. Require the matching
   generation diagnostic, `notifyFailed`, destruction of the in-flight
   object and `FailedToMaterialize` for exactly that JITDylib and
   `process`. Any emission fails the test. Explicitly remove the
   tracker, check its removal key and defunct state, then require
   `SymbolsNotFound`. Failed materialization can already remove the
   symbol. Destruction ends array lifetime without proving the
   allocator returned pages to the OS.

[orc]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/ObjectLinkingLayer.h
[core]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/Core.h
[epc]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/ExecutorProcessControl.h
[memory]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/JITLink/JITLinkMemoryManager.h

## Local evidence and limits

2026-12-22 UTC · `e78010a68f27194854e1fe4e6fc90a085a50d7a4` on
`e67351229a16aec6300e2d6945cfe8bcc6682c83`. Debian 13.7 x86-64,
Linux 6.18.64, GCC 14.2.0-19, binutils 2.44-3, glibc 2.41-12+deb13u4,
Bash 5.2.37, coreutils 9.7, util-linux 2.41.5, mawk 1.3.4, sed 4.9
and diffutils 3.10. Local setup used `source ../pr-reviews/env.sh`.

All five replay statuses matched. The normal worker emitted no
diagnostics. Both generation checks and three transcript controls
passed. The default-tracker variant failed at the intended check.

| Item | SHA-256 |
|---|---|
| run.sh | `aa2c8523d91c2a05d371782b1a7acaafc35e3a764e4c725cc095ac984fa332ab` |
| driver.cpp | `7cd09663ff9ddb6c79260ffc828dde7f0b20e854c12921365ca817e23509c88b` |
| validator.inc | `6981ab77eafcc2917ca1b9b6d833916bc46d65636cee9d0c60afb09326c8504f` |
| deny.cpp | `03be97e9ade0fc2c19e23f7dee8ac85991e781e4bc4251c661964e72ef43daee` |
| deny | `103219ab33f5d035acbe56e682db30efccc950e1fbeb3766c0ffc20808eb0202` |
| Worker stdout | `6b7898b87087f39e39554100200acd70db0b662356849e1fa65a2a7c4fbe1860` |

One earlier development run was discarded. Editing the running Bash
script allowed a linker argument to be read as a command. The host
library lacked execute permission and the run stopped with status 126.
No permissions changed.

The normal worker's 1,028-byte stdout pin came from a development run.
The runner also rejects an object-only prefix, a repeated generation
label and a missing second cleanup receipt.

**AUD-TGT-FINAL-01.** A JITDylib can own several trackers. An earlier
check could miss an object registered on the default tracker and
remove an unrelated empty tracker. The control now changes only the
first object's registration to that JITDylib's default tracker.
Require exit 1, the object-only prefix and the exact wrong-tracker
diagnostic before accepting the positive run.

During development at `c12a0e6`, two separate temporary builds reused
driver and inspector object files with the same flags and worker limits.
Removing the destructor counter increment or changing the finalization
error prefix alone each yielded exit 1 and `failure and destruction`.

These checks concern two fixed synthetic layouts on a trusted host.
No actual OS permission denial, executable mapping, ABI or arithmetic
trial, Catenae compilation, live replacement, concurrency, sanitizer,
device, timing, packaging or release test. The other local modes,
Rust and publication checks are separate.
