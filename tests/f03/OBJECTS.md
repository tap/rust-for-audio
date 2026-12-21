# F03/F04 · Inspect two relocatable objects

**R5 · IV.17, IV.20–22 · pending ADR 0006 · partial V14.** Does
the pinned LLVM backend preserve the two operation orders and produce
only references to local constants? This separate offline trial stops
at object bytes. The target remains excluded. No generated object
is linked, loaded, mapped executable, published or called.

## Local replay

Start in Bash at the repository root on Debian 13.7 amd64, Linux
6.18.64. Use the [trusted LLVM tree and component terms](README.md#replay)
for Clang and LLVM 1:19.1.7-3+b1. Recorded tools were Bash 5.2.37,
GCC and libstdc++ 14.2.0-19, binutils 2.44-3, glibc 2.41-12+deb13u4,
mawk 1.3.4.20250131-1, coreutils 9.7-3 and util-linux 2.41.5-0+deb13u1.
See the Debian packages' copyright files. No downloads or redistribution.

```bash
bash -n tests/f03/objects.sh
bash tests/f03/objects.sh ../llvm19/usr/lib/llvm-19
bash tests/f03/objects.sh
CI=true bash tests/f03/objects.sh ../llvm19/usr/lib/llvm-19
```

The [runner](objects.sh) checks both primary library digests, the
original probe, timeout and prlimit. In a private temporary build it
extracts the pinned frontend up to `testLimits`, closes the namespace
and omits the ORC experiment. GCC builds and links only the host test.
The worker has no standard input. It gets 512 MiB of address space,
5 CPU seconds, an 8,192 byte file limit and a 10 second timeout.
Reject a nonzero exit, unexpected diagnostics or missing success line.
These limits exclude the GCC build and provide no security sandbox.
Each in-memory object must fit 4,096 bytes after emission. This does
not bound the stream's intermediate allocations.

## What the checks distinguish

[emit.cpp](emit.cpp) runs three embedded Clang jobs with the original
file budgets, cc1 options, pre/post O1 verifiers and IR shape checks.
Pin all three optimized IR digests. Use the
[LLVM 19 target machine](https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/Target/TargetMachine.h)
with the original x86_64-unknown-linux-gnu layout, baseline x86-64,
no added features, position independent code, small code model and
default backend optimization. Request verification and emit through
a memory stream.

[inspect.cpp](inspect.cpp) uses the
[LLVM ELF reader](https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/Object/ELF.h).
Require ELF64 little-endian System V AMD64 relocatable files with
no program headers or entry address. The positive objects each
have one global function `process` covering the 17 bytes of `.text`,
a local file symbol and two local constants. Excluding the null
symbol, neither has any undefined symbol. Two `R_X86_64_PC32`
relocations at offsets 4 and 12, addend −4, select offsets 0 and 4
of the eight-byte `.rodata.cst4` pool. Check these associations before
checking exact code, constants and finally the entire object digest.

| Request | Scalar SSE instructions on xmm0 before return | Binary32 constants in reference order |
|---|---|---|
| g1 | mulss, addss | ½, ⅛ |
| g2 | addss, mulss | ⅛, ½ |

Require the following five rejections in the same run.

- Emit the fixed forbidden helper only as a negative specimen after
  checking the expected IR dependency failure. Require the undefined
  global `_Z7ambientf` and its `R_X86_64_PLT32` relocation at offset 1,
  addend −4. Its object digest is observational. Its instruction bytes
  are outside the two positive comparisons.
- Swap the objects in each direction. The file symbol must expose
  each mismatch. Then relabel a copy of g2 as g1. The operation check
  must still reject it.
- Change only the first ELF identification padding byte of a g1 copy.
  Require a digest rejection after the structural checks. This addresses
  review finding AUD-F03-OBJ-01 about detecting a disabled digest test.

## Evidence

2026-12-21 UTC. Tested source `621bf60aabab4ab7c38ab1c9d4798d21473ffbf1`
on base `23ce4bbd460be935bff927cdb05e720aa3b0abfd`. Local setup sourced
`../pr-reviews/env.sh`. Shell syntax and full replay exited 0. Both
positive objects and all five rejections passed with
`F03 object checks passed` and no worker diagnostics. Missing argument
and CI each exited 2. Positive source and optimized IR hashes matched
the [original table](README.md#original-six-trials).

| Item | Bytes when measured | SHA-256 |
|---|---:|---|
| g1 object | 912 | `654882ce70df956aa3535802a904847ab81ac0c19eaa4c482189ff6404afc6cc` |
| g2 object | 912 | `f93261d2bc8a7fc9f2b373cb06a7b8e520c663da25cf7e36e899efc5b31b48bc` |
| helper object | 768 | `a9a542298523311197c8045fae6019daa8fb086b8a34ea337ed4d9fc9e68fa8d` |
| temporary host harness | — | `14bc50f71fbbdd4290b50423bcb2b95acc8ed57ef4bf59c49b9b8c4e6c6d8f46` |

The two positive object pins came from local development emission
before the acceptance build. Compare printed source, harness and
helper object hashes manually. The run trusts the checkout and tools.
Section indices, instruction encodings and digests are specific to
these inputs and this LLVM build. Reject other layouts. This is no
parser for untrusted bytes and no general import or ABI verifier.

The unchanged definition-only and limits replays were outside this
run. No Catenae, runtime arithmetic, symbol resolution, materialization,
memory protection or recovery evidence. No new syscall trace or
latency claim. The Rust workspace, book, hardware and package were
untouched and their checks skipped. V08, V14, V17, F03/F04 and owner
admission remain open.
