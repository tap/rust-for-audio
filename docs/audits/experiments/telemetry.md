# Telemetry follow-up review

2026-12-21 UTC · base [439f0a9](https://github.com/tap/rust-for-audio/commit/439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c)

**Ready for owner review for the synthetic renderer experiment.**
Independent review challenged `7c72897` and rechecked
`28cafb99cded74de6a0d09b2fe8ce3dbf6f3591d` for F07, III.24 and V15.

- **AUD-F07-UI-08 · Medium · addressed.** A 4,096-byte third transfer
  was missed when the test used pull 2's peaks. The
  [worker](../../../tests/f07/producer.js) lines 22–29 and 58–67
  measures detached transfers and supplies a final summary. The
  [renderer](../../../tests/f07/renderer.cjs) lines 90–95 and 123–125
  uses it after the last acknowledgement. The mutation now fails.
- **AUD-F07-UI-09 · Medium · addressed.** Removing either pull identity
  or backing size validation could pass, as could a future timestamp.
  Renderer lines 26–40 and 58–89 check reply identity, independently
  challenge both guards and bound finite display ages to 0–100 ms.
  All three mutations now fail for their expected reasons.

The reviewer used Node 24.22.3 with simulated time and DOM, real
transferable buffers and both stall durations. Baseline simulations,
syntax, seven tests, digest and whitespace passed. The author
[ran Chromium and the four mutations](../../../tests/f07/README.md).
Renderer CPU including the deliberate busy loop exceeded the virtual
budget. No isolated producer cost, audio load or packaged host evidence.
F07 stays open.

Owner adjudication pending. No new release or licensing decision.
