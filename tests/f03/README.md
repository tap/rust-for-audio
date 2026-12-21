# F03 • Stop at ORC definition

**Phase 0 local prototype, R5 / IV.17–21 / ADR 0006 / partial V14.** Can
embedded Clang lower two fixed C++ template compositions to verifiable LLVM
intermediate representation (IR), with the same exported name in two
overlapping generations? These are original arithmetic fixtures. There is no
Catenae dependency, fallback, interpreter or generated native code in this
experiment. [F03 and F04](../../docs/FEASIBILITY.md) remain open.

## Replay

Start at the repository root in Bash on Debian 13 amd64. Use a trusted
development tree for Debian LLVM and Clang **1:19.1.7-3+b1**. For this run the
signed trixie package index supplied SHA-256 digests for `llvm-19-dev`,
`libclang-19-dev`, `libclang-common-19-dev`, `libclang-cpp19` and
`libclang-cpp19-dev`. Extract those verified amd64 packages into one private
tree with `dpkg-deb -x`, preserving relative symlinks. The host provides
`libllvm19` at the same pin and its runtime dependencies. LLVM project code
uses Apache-2.0 WITH LLVM-exception. Consult each package's
`usr/share/doc/<package>/copyright` for component terms. No package or build
product accompanies the fixture.

```bash
bash tests/f03/run.sh ../llvm19/usr/lib/llvm-19
TRACE=1 bash tests/f03/run.sh ../llvm19/usr/lib/llvm-19
```

Replace the argument with the location of the extracted tree's
`usr/lib/llvm-19`. The [runner](run.sh) checks both primary shared library
digests, builds the harness with GCC, prints local hashes and removes its
private directory on exit. It expects trusted development headers and system
tools. The second command requires permission to trace the harness using
`strace`. Keep all outputs local. No network, device, checkout of another
project, installed Clang driver or LLVM command-line tools needed.

## What would distinguish the generations?

[probe.cpp](probe.cpp) generates only six fixed trials in sequence. Each
virtual source is at most 128 bytes, with at most one virtual header of at
most 256 bytes. There are no input paths or user expressions in the probe.
Each successful composition has two stages, one scalar binary32 sample and
one return, with no state or scratch. At input zero the analytical
predictions are 1/8 for gain then offset and 1/16 for offset then gain.
**No sample was processed.** The executable checks the following instead.

1. Use a fresh memory-only filesystem, compiler and LLVM context per trial.
   Supply `/fixture/stage.h` and the virtual translation unit. See `args` for
   the complete cc1 invocation. C++17 freestanding mode, no system or built-in
   include roots, no SDK or resource headers, `-undef`, no user macro
   definitions, `-ffp-contract=off`, and x86-64 baseline target
   `x86_64-unknown-linux-gnu`. Clang still defines language-required macros.
2. Verify before and after LLVM's default O1 module pipeline. Require exact
   source and module names, target data layout and an external C
   `float process(float)` definition. No other functions, globals, aliases,
   indirect functions or module assembly. Require precisely multiply by 1/2
   followed by add 1/8 for g1 and the reverse for g2, checking operand flow,
   constants, return and absence of fast-math flags. Reject a stale module
   path and the wrong order for each generation.
3. Let LLVM's On-Request Compilation (ORC) layer derive the IR symbol
   interface. Require a single callable, exported `process`. Define g1,
   require a duplicate-definition error for g2 in g1's namespace, then
   successfully define that same unit in g2 while g1 still exists.
   Shut down the session. There is no lookup, linking layer or memory
   manager. The session uses `UnsupportedExecutorProcessControl`. The custom
   materialization hook aborts if reached.
4. Independently remove the header, break an expression, rename the entry
   and reference an external helper. Require specific frontend failures in
   the first two trials and the intended IR rejections in the others.
   No rejected control enters ORC.

See the official LLVM 19.1.7 sources for
[Clang actions](https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/clang/include/clang/CodeGen/CodeGenAction.h),
[ORC IR units](https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/Layer.h)
and [definition ownership](https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/Orc/Core.h).

## Local observations

2026-12-21 UTC, base `a5e848755f33fce17c04c23a710ebb4fd911a86e`
plus the source hashes below. Debian 13 x86-64, Linux 6.18.64, Bash 5.2.37,
GCC and libstdc++ 14.2.0-19, binutils 2.44-3, glibc 2.41-12+deb13u4,
coreutils 9.7, strace 6.13, mawk 1.3.4 (20250131). No generated artifacts
persist. Digests below use SHA-256. IR fingerprints cover the module's text,
including its path, so structural assertions remain necessary.

| Item | Digest |
|---|---|
| run.sh | `ae805f3acd2a2c8b922b5df0c051b6755154c755347823afccec6aff9e9cdf93` |
| probe.cpp | `2558c04ffa2489e6df8701beb023bcf339e4a441b9eb3c0259323ab239f3c004` |
| temporary harness | `fe887c346e5ec7863e6490e60ca2f50ac393abfa057b4491a3f6225e4af977d0` |
| virtual header | `e622f81ebb7dd6bf6aaffb79ec2f0b809c44d1e35cc380226e76526956b11dc2` |
| g1 source | `2c93c6180ac813ff3bf74380b0c2efa8b5e9242fd95dd456e44645e98b18866e` |
| g1 initial IR | `f06d41e101fdccbaefc3d49dddbc1dca7da9c525a6cf544f27060cab7b476bbe` |
| g1 optimized IR | `25b7fb3797230d9ceef05cdc91c823579acf145bf73977fa8cbb822e7f6278ee` |
| g2 source | `2b461f638e13e9c5af3f6be362dbf344d2a96256d92cf2c88a2c3d07e059e36c` |
| g2 initial IR | `b068467ba6a69bebcb6cf5a980190d59a12c6050fad61085f36bc264487f729f` |
| g2 optimized IR | `dce91398f10ea35231fb7d4b9e146b5e005ce011226525f4fcee4db1106868bb` |

Both replay commands exited 0 with `F03 definition checks passed` and
identical hashes. Peak resident size was 60,116 KiB normally and 61,080 KiB
under strace. The no-argument runner and the normal command prefixed with
`CI=true` each exited 2 before building. `bash -n tests/f03/run.sh` passed.

Both negative diagnostics are intentional. Clang identified the missing
header at line 1 (1128) and the malformed expression at line 2 (1508).
The ORC collision identified `process`. The trace command printed
`F03 trace checks passed`. From the first flushed `F03 begin` marker in
main, strace observed no matching open, creation, process launch, or
`PROT_EXEC` requests in the traced syscall set. This excludes the GCC
build and the dynamic loader's startup mappings and supplies no proof of
write exclusion during execution. Initial tracing required permission for
ptrace. A development build lacked the ORC error header and an earlier
replay was invalidated by editing its shell script mid-run. Both were
superseded by the replays above.

## What remains open

- This small prototype supports further work on the embedded frontend and
  separate ORC namespaces. Keep the target excluded pending F04 review.
  The helper rejection is a narrow IR check. Backend-added references,
  target features, ABI, symbol resolution, executable-memory denial and
  permissions, materialization, invocation and code lifetime are untested.
- No untrusted input, decoder, migration, queue or native execution.
  Peak resident memory includes shared pages. Compiler memory budgets,
  boundary plus one and overflow testing, repeated latency distributions,
  runtime arithmetic and V08 differential predictions for actual F01
  specializations remain pending. There is no cache, live recovery,
  publication or substitution test.
- V01–07 and V09–13/V15–16 concern other targets and checks. No Rust,
  manual, packaging or device change. Independent review and V17 transitive
  dependency, license, hosted or release permission checks remain open.
