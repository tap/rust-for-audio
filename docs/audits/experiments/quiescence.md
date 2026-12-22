# Reader lifetime follow-up review

2026-12-22 UTC · base [52c9b3b](https://github.com/tap/rust-for-audio/commit/52c9b3b2dc884854e1fc68696e3a328044d8761e)

**Ready for owner review for one fixed shutdown order.** Independent
systems and verification review of `1222e493c9f7f0b3ab117420979f5c462119a684`,
`3eed85043e9027ef86d6eb6200417256a4a7f45e` and
[the report](../../../tests/f04/QUIESCENCE.md) at
`8f2ae74fa037373d6800b54984ecec8158da78ba`.

**AUD-TGT-QUIET-01 · Medium · addressed.** R5, IV.27–28, V10/V14.
A successful close could still release another reader's file.
Swapping the descriptors after stop would preserve both mappings
and all the original checks. [The controller](../../../tests/f04/quiescence.c)
lines 53–64, 117 and 158 now compares device and inode before release.
[The runner](../../../tests/f04/quiescence.sh) lines 42–44 requires the
swapped variant to report the wrong file before closing it.

The reviewer traced semaphore handoffs, each join, state destruction,
finalization and unmapping. Bash and C17 syntax checks covered the
runner, probe and all five mutated sources. Source hashes matched.
The 20 runs and sanitizer observations are author evidence. The first
leak check failed under sandbox restrictions and passed on a permitted
local replay. [AUD-TGT-03](../target/REVIEW.md#admission-blockers)
remains open for actual backend safety. This schedule cannot establish
race freedom, recovery or executable memory lifetime.

Owner adjudication pending. No new release or licensing decision.
