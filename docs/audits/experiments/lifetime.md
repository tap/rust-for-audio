# Lifetime follow-up review

2026-12-22 UTC · base [f5eb158](https://github.com/tap/rust-for-audio/commit/f5eb158a58bad62dceef9734aa97baa9efcdd30e)

**Ready for owner review of the Linux data experiment.** Independent
systems review of `b900e597c83cc2e677160c82b2d1aa7173ea5429`,
`76f087c44fec96ad915c732848e99711900eee71` and
[the report](../../../tests/f04/SEALS.md) at
`b2d4f08315b32a37fd4e118a3dc38f78cfdc314b`.

**AUD-TGT-SEAL-01 · Low · addressed.** An invalid argument could have
counted as evidence of a live writer. [The probe](../../../tests/f04/seals.c)
lines 69–75 now requires EBUSY for that diagnostic. The
[runner](../../../tests/f04/seals.sh) lines 35–41 also tests an invalid
flag with the same writer present and requires a distinct failure.
The reviewer checked both paths, syntax and source hashes. The report
now identifies the exact omitted seal in the third control.

Native execution and binary hashes are author evidence. One shared
data page demonstrates the risk of a retained writer and the lifetime
of a reader after descriptor closure. This covers part of R5,
IV.21/27/33 and V14. [AUD-TGT-03](../target/REVIEW.md#admission-blockers)
remains open for actual backends, executable permissions, aliases
and concurrent retirement.

Owner adjudication pending. No new release or licensing decision.
