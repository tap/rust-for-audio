# Performance follow-up review

2026-12-21 UTC · base [22b6826](https://github.com/tap/rust-for-audio/commit/22b68269947badedc4172296d6c81e80f58a5612)

**Ready for owner review of an offline report checker.** Independent
DSP and verification review of `4c4ee6d` with recheck at
`2548e579918b53e965cc3a8dae935fc87b2197a0`.

**AUD-F06-report-01 · low · V11–12.** The fixture and checker shared
the expected profile, pins and counters. The reviewer removed the
instrumentation requirement in memory. The original identity and limit
cases still passed. [The revised fixture](../../../tests/f06/test_validate.py#L12-L30)
specifies independent expectations. The reviewer saw three tests pass,
then fail with that mutation under Python 3.12.14.

The reviewer also checked rejection of the last callback at 666,667 ns,
a missing completed fade, a boolean free count and a floating-point
callback count. The historical observation, observer binary and
disassembly matched the recorded digests. Both revisions passed whitespace
checks. No independent build, hardware or timing rerun.

The [protocol](../../../tests/f06/DEVICE.md) requires external evidence
of provenance, target identity, resources and workloads. A consistent
report cannot authenticate those facts. The earlier rejection stands.

Owner adjudication pending. No new release or licensing decision.
