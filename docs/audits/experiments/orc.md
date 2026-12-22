# Orc follow-up review

2026-12-22 UTC · base [f5eb158](https://github.com/tap/rust-for-audio/commit/f5eb158a58bad62dceef9734aa97baa9efcdd30e)

**Ready for owner review of synchronous refusal only.** Independent
compiler and verification review of `bd698c0281cbc55f5e96d5cec7c05e0927d02aff`
and [the report](../../../tests/f03/refusal/README.md) at
`1110642e4796a503f1d798bef1f65c7e346ed8ce` and
`67e3420df0930c683dc64fa57e69bda2c25f4ed8`.

- **AUD-TGT-ORC-01 · Low · addressed.** A check ignoring the graph name
  could miss a mixup between generations. [The fixture](../../../tests/f03/refusal/refuse.cpp)
  lines 96–98 now substitutes the other name alone. The author's
  weakened comparison failed with the expected identity diagnostic.
- **AUD-TGT-ORC-02 · Low · addressed.** Absence after tracker removal
  cannot establish when the symbol disappeared. LLVM 19.1.7
  `Orc/Core.h` lines 648–653 documents removal on materialization
  failure. Report lines 6–7 and 63–65 now limit the claim to the
  observed sequence.

The reviewer checked the pinned headers, shell syntax, driver hash
and independently reconstructed transcript. Five changes including a
repeated first generation and premature termination missed the pin.
Native replay is author evidence. Neither lookup received storage for
generated code. R5, IV.21/26–27/33 and V14 still need evidence for
binding, executable memory, concurrent use and retirement. The
[target blockers](../target/REVIEW.md#admission-blockers) remain open.

Owner adjudication pending. No new release or licensing decision.
