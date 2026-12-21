# Native target review · Linux x86-64

**Block the first generated call, including offline calls.** Keep the
definition, object inspection and denial fixtures separate. Their results
justify more preparation work. No real target meets [F04](../../FEASIBILITY.md#f04--target-and-package).
The compiler choice in [ADR 0006](../../decisions/README.md) remains pending.

2026-12-21 UTC · [reviewed tree 462b356](https://github.com/tap/rust-for-audio/commit/462b356c59ab073cf030c48d78e64d4cfcc3914a)
after #29–32. Independent compiler and supply-chain review, R5/R7,
IV.17–28 and IV.33, V08–10 and V14/V17. All findings below are open at
that revision, unassigned and pending owner disposition and independent
recheck. The blockers apply to target admission. The two low findings
concern the evidence checks.

## What survived inspection

- [probe.cpp](../../../tests/f03/probe.cpp) lines 103–162 and 191–214
  use a bounded virtual source and header, x86-64, contraction off and
  one C calling convention entry taking and returning a float. The two
  optimized operations must use the specified constants and operand order
  without fast-math flags.
- [emit.cpp](../../../tests/f03/emit.cpp) lines 11–51 and
  [inspect.cpp](../../../tests/f03/inspect.cpp) lines 21–103 check the
  module layout and a closed set of relocatable ELF64 objects. Both
  positive pins require two local PC-relative constant references. The
  unresolved helper is a rejection specimen. There is no loaded symbol,
  paired caller or runtime floating-point observation here.
- [denial.c](../../../tests/f04/denial.c) lines 47–85 intentionally block
  ordinary protection changes after removing write access. A data page
  stays read-only through refusal and is released. This checks one
  syscall path under an added policy. It cannot qualify an executable
  allocator, a real loader or a different platform.

## Admission blockers

**AUD-TGT-01 · Blocker · IV.17/20/33 · V14/V17 · Compiler inputs.**
[objects.sh](../../../tests/f03/objects.sh) lines 14–34 pins two shared
libraries and selects a private search directory. The [survey below](#static-dependency-survey)
found 15 further candidate libraries. A change to a dependency such as
`liblzma.so.5` would leave both top-level hashes unchanged. Neither the
selected headers nor all resolved runtime paths are independently bound.
Record the complete trusted build and loader inputs, including symlink
targets, compiler resources, effective macros, SDK, flags, startup and
late reads. Compare actual resolutions with an independently approved
manifest. Require rejection of a substituted dependency or unexpected
search root before target use. Repeat from a clean installed package and
review rights separately. Start here while generated execution is disabled.

**AUD-TGT-02 · Blocker · IV.20–23 · V08/V14 · Entry and arithmetic.**
[probe.cpp](../../../tests/f03/probe.cpp) lines 244–249 and 292–306
define two namespaces with a materializer that aborts. The separate object
trial omits ORC. A correct file cannot establish which entry a future
caller would reach. A CPU flag survey in
[preflight.py](../../../tests/f04/preflight.py) lines 72–85 cannot
establish the active thread's rounding or subnormal behavior either.
Require a reviewed caller contract, host feature and floating-point
checks, completed local bindings, empty forbidden imports after relocation
and generation-to-entry evidence before calling. Deny wrong ABI, stale
owner, missing helper and deferred binding before publication. Only after
the execution prerequisites are approved, verify forced execution without
fallback. For a scalar input of ½, predict ⅜ for gain then offset and
5/16 for offset then gain. Include the independent [strict arithmetic
witnesses](../../ARCHITECTURE.md#arithmetic-modes). These fixtures supply
no actual Catenae compilation evidence.

**AUD-TGT-03 · Blocker · IV.21/26–28/33 · V09/V10/V14 · Memory and lifetime.**
[preflight.py](../../../tests/f04/preflight.py) lines 37–69 compares a
synthetic permission history. The real refusal above never reaches an
executable state. Require a target-specific policy and independent
mapping and alias evidence from emission through teardown. No writable
access may remain during execution. Rehearse permission denial in the
actual loader with zero entry calls or publications and complete cleanup.
Verify that cold failure stays stopped, a failed replacement preserves
the old continuation and late work cannot replace the current job.
Require quiescence, finalization and state destruction before code removal.
Keep unloading disabled and bound retention until those traces exist.
The [confined restart](../../../tests/f02/RESTART.md) and
[rejected audio profile](../../../tests/f06/PAIRED.md) leave live use closed.

## Reproduced evidence defects

Both reviewers reproduced these cases independently on the reviewed tree.
They provide no evidence that earlier recorded runs were corrupt.

- **AUD-TGT-C01 · Low · IV.20–22 · V14.**
  [preflight.py](../../../tests/f04/preflight.py) lines 48–58 uses
  equality alone for generation identity. In CPython 3.12.14 start from
  the matching fixture, replace both generation fields with `True` and
  request 1, or use 7.0 and request 7. Also set all three to `None`.
  Each returns no denial. Require exact integer types at each position,
  including the requested ID, and reject each substitution independently.
- **AUD-TGT-C02 · Low · IV.17 · V14.**
  [run.sh](../../../tests/f03/run.sh) lines 41–48 checks a start marker
  and forbidden calls. With mawk, extract lines 44–46 as the rule. Feed
  just one successful write of the start marker. The rule returns 0.
  Appending an `openat(` line returns 1. A truncated record could therefore
  count as complete. Require ordered, unique start and completion markers
  and a clean process exit. Reject missing, repeated or reversed markers,
  wrong status and a forbidden call after start.

## Static dependency survey

From the repository root in Bash on Debian 13.7 amd64, Linux 6.18.64,
with the [trusted F03 inputs](../../../tests/f03/README.md#replay) for
Debian LLVM/Clang 1:19.1.7-3+b1. Local tools were GNU readelf 2.44,
coreutils 9.7, Bash 5.2.37, mawk 1.3.4 and CPython 3.12.14. See Debian
package copyright files and the [Python license](https://docs.python.org/3.12/license.html).
Keep local inventories private.

```bash
root=../llvm19/usr/lib/llvm-19
clang="$root/lib/libclang-cpp.so.19.1"
llvm=/usr/lib/x86_64-linux-gnu/libLLVM.so.19.1
sha256sum "$clang" "$llvm"
readelf -W -h -d "$clang" "$llvm"
python -ISB docs/audits/target/inventory.py "$root"
```

Both input hashes matched [objects.sh](../../../tests/f03/objects.sh)
lines 17–18. Both showed little-endian ELF64 x86-64, a
`$ORIGIN/../lib` runpath and `NODELETE`. Do not infer compiler library
unloading from removal of an ORC generation.

The [helper](inventory.py) at `880ce029b52487ce9966f5afd653d3c6f566f5c1`
reads ELF metadata using readelf. It selects the staged Clang file and
maps every other required name to the host's
`/usr/lib/x86_64-linux-gnu`. It checks each resolved parent directory
and shared library name. The pair names 11 additional direct candidates.
Transitive dependencies add libtinfo, libbsd, libmd and liblzma. The
17 records contain 46 NEEDED entries. Compare the printed inventory digest
manually with
`4e153edbe0b550de8421c338f50fb85bfea01895b792b7e9a9d3e5e5c50154b5`.
Missing input, a nonexistent tree and CI mode each failed.

This is one static selection on trusted, stationary files. Actual
[loader resolution](https://man7.org/linux/man-pages/man8/ld.so.8.html),
runtime opens and the host executable's own dependencies require separate
observation. No independent compiler build, native execution, live
protection changes, audio, installed package or release trial. No Rust
or manuscript changes. Licensing and deployment permissions remain open.
