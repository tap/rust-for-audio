# F03/F04 · Where do the relocated operands point?

**R5 · IV.20–23 · pending ADR 0006 · partial V14.** This Linux
experiment applies LLVM's x86-64 relocation arithmetic to a private
data copy for each of two fixed objects. All target addresses are
simulated integers. There is no executor, conversion to a pointer,
permission request, generated call or publication. Keep the target
excluded under [AUD-TGT-02](../../../docs/audits/target/REVIEW.md#admission-blockers).

## Replay on the pinned host

Use the trusted [Debian LLVM/Clang tree](../README.md#replay) at
1:19.1.7-3+b1 (Apache-2.0 WITH LLVM-exception) and the same [host
and build tools](../OBJECTS.md#local-replay) plus GNU sed 4.9-2+deb13u1.
See package copyright files for component terms. No downloads or
redistribution. From the repository root run separately in Bash.
Expect statuses 0, 0, 2 and 2.

```bash
bash -n tests/f03/relocation/run.sh
bash tests/f03/relocation/run.sh ../llvm19/usr/lib/llvm-19
bash tests/f03/relocation/run.sh
CI=true bash tests/f03/relocation/run.sh ../llvm19/usr/lib/llvm-19
```

[run.sh](run.sh) pins the two main libraries, three source files,
timeout and prlimit. In a private build, extend the existing [emitter
and inspector](../OBJECTS.md#what-the-checks-distinguish) after all
original checks. Pass only the two verified 912-byte objects. The
object referencing the forbidden helper goes no further.

GCC builds the host harness at -O0 for baseline x86-64. The worker
has no standard input. Use a 512 MiB address space, 5 CPU seconds,
10 seconds wall time, 8,192 bytes per file and no core dump. These
limits exclude the build. Trust the checkout, toolchain, headers and
runtime libraries. No sandbox or complete dependency review.

## Independent predictions

The first instruction reads a constant relative to the next instruction
at entry + 8. The second uses entry + 16. Each constant occupies four
bytes, so the second target is pool + 4. Predict both signed displacements
by subtracting those next-instruction addresses from the targets.
The layout is deliberately different for each generation.

| Object | Entry label | Pool label | Expected displacements | Expected scalar operations in order |
|---|---|---|---|---|
| g1 | 0x10000 | 0x11000 | +4088, +4084 | multiply by ½, add ⅛ |
| g2 | 0x22000 | 0x20000 | −8200, −8204 | add ⅛, multiply by ½ |

[fixup.cpp](fixup.cpp) uses the pinned LLVM 19.1.7 interfaces.

1. Reject implicit execution on read. Build two borrowing [ELF
   graphs][elf] while their original object strings stay alive.
   Require a unique strong `process` at offset zero covering all
   17 bytes of text, with two local symbols in one eight-byte pool.
   Require zero externals and only LLVM's unreferenced absolute
   placeholder for ELF symbol zero.
2. Check every [graph][graph] edge before writing. Require exactly
   two local [Delta32][fixup] edges at text offsets 4 and 12,
   addend −4, targeting those symbols in order. Reject a different
   target, addend, out-of-bounds write position or kind before any
   fixup. Restore and recheck the edges.
3. Require a separate writable copy of the text. Apply LLVM's
   `x86_64::applyFixup` once to each edge. It writes the signed
   difference between target and field addresses plus the addend.
   No global offset table is needed. The untouched and partially
   fixed images must fail.
4. Recheck the graph including external symbols and current addresses.
   Independently decode the signed little-endian fields from the
   resulting bytes. Add each to the corresponding next-instruction
   address and compare with the expected local slot. Also require the
   entire instruction and constant byte strings to match the predictions.
5. Reject substitutions of the entry label, pool label and generation
   name separately. Reject byte changes in the first instruction, each
   displacement, the return and the pool. Finally insert a forbidden
   external symbol into the graph and require rejection again. Discard
   both graphs when the experiment ends.

[elf]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/JITLink/ELF_x86_64.h
[graph]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/JITLink/JITLink.h
[fixup]: https://github.com/llvm/llvm-project/blob/llvmorg-19.1.7/llvm/include/llvm/ExecutionEngine/JITLink/x86_64.h

## Evidence and limits

2026-12-22 UTC, Debian 13.7 x86-64 Linux 6.18.64. Code
`6ade641d2fd16abb6b957cea931dd67bf889dd08` on
`52c9b3b2dc884854e1fc68696e3a328044d8761e`. Local setup used
`source ../pr-reviews/env.sh`.

Independent review found two issues in development.

- **AUD-TGT-RELOC-01.** Reading entry and pool labels once before
  relocation could miss subsequent reassignment. Each check now
  reads the current graph. In separate temporary builds, substitute
  `want.entry` for `current.entry->getAddress().getValue()` or
  `want.pool` for `data.getAddress().getValue()` in the validator.
  Both variants exited 1, respectively reporting `wrong entry accepted`
  and `wrong pool accepted`. These checks reused development driver and
  inspector object files with the same flags and worker limits.
- **AUD-TGT-RELOC-02.** The first repair at `262d47f` failed
  compilation with `-Werror=unused-result`. The updated test verifies
  that the writable view is 17 bytes and distinct from the original.

All four replay statuses matched. Both generations matched the predicted
bindings. All 15 negative checks per generation passed. The worker
produced no diagnostics. The exact transcript pin came from a development
run. It includes the [source, IR and object identities](../OBJECTS.md#evidence)
and both relocated images. Truncating at the object checks and changing
the second generation label to the first both failed comparison.

| Item | Observed SHA-256 |
|---|---|
| Temporary driver.cpp | `3ee26293152e490167b55f6aef5e7efd149d14a56084fd1e4f5a1c1b7d54969d` |
| Temporary host harness | `1192507d2c84015cc5034b1b6c05f006ea1e8423b6554a87e518ea23170d2272` |
| Worker stdout | `2de442223cc09316ca8ae7351a20c04e2dcdaf65a8adf901e9901744dc9319b4` |

The [ORC refusal](../refusal/README.md) remains a separate experiment.
This one calls LLVM's fixup routine directly on two fixed layouts. No
full linker pipeline, loader allocation, executor lookup, actual entry
identity, ABI exercise or numerical observation. Neither experiment
verifies Catenae, memory permissions, concurrency or safe retirement.
No sanitizers, Rust, book, timing, device, installed-package or release
tests in this fixture. F03/F04 and the target blockers remain open.
