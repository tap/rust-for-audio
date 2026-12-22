# Hardware follow-up review

2026-12-21 UTC · base [3698042](https://github.com/tap/rust-for-audio/commit/36980427c5b1ce0668808f87d10b9e02368d22f5)

**Ready for owner review of the exploratory lab.** Independent safety
and verification review of `779b1b3`, `166b671` and the
[documentation](../../../tests/f06/lab/README.md) at
`bc3efd54fa3570806332634d751da5951d1da444`.

- **AUD-LAB-01 · Low · addressed.** A late callback could complete
  during teardown after the deadline. The [controller](../../../tests/f06/lab/src/main.rs)
  lines 42–47 and 157–162 now latches timeout first. The Rust regression
  simulates a late final count.
- **AUD-LAB-02 · Medium · addressed.** Windows newline conversion could
  break the workload pin. The [attribute](../../../tests/f06/.gitattributes)
  explicitly selects LF for the original source. The reviewer checked
  the effective attribute.
- **AUD-LAB-03 · Low · addressed.** The [parser](../../../tests/f06/lab/observe.py)
  now rejects noncanonical durations in calibration and rows.
  The reviewer ran four Python tests.
- **AUD-LAB-04 · Medium · addressed.** A mislabeled runner could record
  the wrong OS. The [manual workflow](../../../.github/workflows/audio-lab.yml)
  lines 56–68 compares the requested target, OS and host platform.
  Of 54 mocked combinations only the two valid platform and revision
  matches reached the mock capture.

The reviewer inspected the CPAL API, controls and limitations. No live
job or device trial. Build and rehearsal evidence is from the author.
External runner isolation, approvals and platform verification are
prerequisites. The earlier F06 timing rejection remains in force.

Owner adjudication pending. No new release or licensing decision.
