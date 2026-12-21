# Denial follow-up review

2026-12-21 UTC · base [23ce4bb](https://github.com/tap/rust-for-audio/commit/23ce4bbd460be935bff927cdb05e720aa3b0abfd)

**Ready for owner review of the isolated refusal case.** Independent
compiler and target safety review of `61d5f14`, `7b6b68f`, `1abcf21`
and the [replay record](../../../tests/f04/DENIAL.md) at
`a6c5cf90a643164db6f1331b8e7dd440fbcbeb75` for F04 and V14.

- **AUD-F04-DENY-01 · Low · addressed.** Checking the mapping after
  allocation could detect implicit execution too late. The
  [probe](../../../tests/f04/denial.c) at lines 62–69 now rejects a
  failed personality query or READ_IMPLIES_EXEC before allocation.
- **AUD-F04-DENY-02 · Low · addressed.** A malformed address could
  fail on syntax alone. The [runner](../../../tests/f04/denial.sh)
  at lines 29–56 binds the trace to one page and substitutes a
  different valid aligned address as a negative control.

The reviewer checked source, runner, shell syntax, digests and whitespace.
The author obtained the binary digest and traced the refusal and cleanup.
The added process policy deliberately denies the syscall. This supplies
no independent platform prohibition, writable alias proof or successful
JIT transition. Generated execution remains disabled.

Owner adjudication pending. No new release or licensing decision.
