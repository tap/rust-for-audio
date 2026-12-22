# Relocation follow-up review

2026-12-22 UTC · base [52c9b3b](https://github.com/tap/rust-for-audio/commit/52c9b3b2dc884854e1fc68696e3a328044d8761e)

**Ready for owner review of the two fixed graph layouts.** Independent
compiler and verification review at `262d47f111246f862a41f649a64ceaee6fdd1838`,
`6ade641d2fd16abb6b957cea931dd67bf889dd08` and
[the report](../../../tests/f03/relocation/README.md) at
`67929b27043ef66d3e5b92f31a83f916e1ba735b`. R5, IV.20–22 and V14.

- **AUD-TGT-RELOC-01 · Low · addressed.** Reusing cached addresses
  could hide movement after fixup. [The validator](../../../tests/f03/relocation/fixup.cpp)
  lines 125–148 reads back the current graph and changes the entry and
  pool separately. The author's two stale-address builds each failed
  for the intended reason.
- **AUD-TGT-RELOC-02 · Medium · addressed.** The first fix discarded
  a required return value and failed the GCC build. Lines 122–124 now
  verify the size and independence of the writable copy. The reviewer
  repeated the C++17 syntax check using the runner's warning policy.

From LLVM 19 headers, source and object pins the reviewer independently
predicted both complete images, four signed displacements and the
963-byte transcript. All 7,704 single-bit changes and 963 shorter
prefixes missed its pin. The reviewer checked the driver hash, shell
syntax and 15 negative cases per generation by inspection.

Native harness replay and binary hashes are author evidence. The labels
are simulated addresses. [AUD-TGT-02](../target/REVIEW.md#admission-blockers)
remains open for the complete linker, actual entry binding, ABI and
arithmetic. No executable memory or generated invocation was tested.

Owner adjudication pending. No new release or licensing decision.
