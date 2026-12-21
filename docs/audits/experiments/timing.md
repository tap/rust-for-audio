# Timing follow-up review

2026-12-21 UTC · base [23ce4bb](https://github.com/tap/rust-for-audio/commit/23ce4bbd460be935bff927cdb05e720aa3b0abfd)

**Ready for owner review as a rejected synthetic profile.** An
independent real-time and verification reviewer checked the frozen
protocol at `a14e7bd66712ef5608a4aab50196e0813fdb46b6`, capture at
`c71acbfec1515671733ad90b87ffb02708f68d8f` and final validator at
`d3b2f43375b88e582a50a2d8c31754c6148b58e5` for F06, V11–12.

The [eight reports](../../../tests/f06/paired-observation/) show three
of four A and four of four B runs above the work limit. Six exceeded a
period. Only 4B recorded cgroup throttling in the measured interval.
The reviewer checked both local manifests, the archived copies and
[table arithmetic](../../../tests/f06/PAIRED.md). Worker accounting
windows extend beyond observer timing. No individual delay has a
demonstrated cause.

- **AUD-RT06-PAIR-01 · Low · addressed.** The frozen runner could accept
  a lone or conflicting verdict. Separate [post-run validation](../../../tests/f06/check_pairs.py)
  at lines 38–69 checks complete summaries, counts and outcome.
- **AUD-RT06-PAIR-02 · Low · addressed.** A 2 ms first call in 3B
  would contradict the single recorded fade overrun with a different
  maximum. The [controls](../../../tests/f06/test_check_pairs.py)
  at lines 10–37 exercise this and the earlier report mutations.

Static review and data checks only. The author ran the single series
and the offline tests. Summaries do not establish individual sample
timings or qualify a device. Live admission stays closed.

Owner adjudication pending. No new release or licensing decision.
