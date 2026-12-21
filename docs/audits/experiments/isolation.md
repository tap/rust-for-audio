# Isolation follow-up review

2026-12-21 UTC · base [439f0a9](https://github.com/tap/rust-for-audio/commit/439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c)

**Ready for owner review for the trusted fixed worker.** Independent
review at `e649c53a43794b9946e01d53e516b97f19f4b27b` verified the
library, source, interpreter, supervisor and prlimit hashes, shell
syntax and whitespace. The reviewer reconstructed the two
[stream pins](../../../tests/f03/limits.py) at lines 16–17 from prior
output, normalizing only the RSS digits. No independent timing run.

**AUD-F03-LIMIT-01 · Low · addressed on re-review.** A single parent
interrupt while waiting could strand a stopped child. At lines 43–47
cleanup now kills and reaps an unfinished child before propagating the
interrupt. Lines 81–97 check the order using a mock. This test failed
on the original cleanup and passed with the fix. Review verified the
corrected digest and control flow. The [two full
replays](../../../tests/f03/LIMITS.md) distinguish the author run
before that fix from the subsequent integration run with it applied.

F03/F04 and V14/V17 stay open. Resource limits apply to this Linux
child. The tests cover neither hostile workloads nor uncatchable
parent death. No generated code ran or became available for use.

Owner adjudication pending. No new release or licensing decision.
