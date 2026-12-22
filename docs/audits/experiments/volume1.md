# Volume I · independent review of I.21–26

2026-12-22 UTC · base `665a2f66319eb9c22a6ac0650187dd21004ed030`.
**Ready for owner review as a teaching draft.** An independent reviewer
checked Rust, newcomer progression, DSP behavior, verification and
layout on x86-64 Linux. Author replay is recorded
[separately](../../../foundations/REPLAY.md#volume-i-replay).

## Findings and rechecks

- **AUD-I25-BOUND-01 · Low · R1/R2, V04/V08 · addressed.** At
  `8a82f6672b0e08f3ff217b60ef816ac2c849451f`, changing the inclusive
  test to strict or scaling tolerance by actual magnitude passed
  despite violating the exercise. The [boundary tests](../../../foundations/answers/response.rs)
  now include the exact floor and the next float. Both mutations
  failed in debug and release on independent recheck at
  `e056a770b29f80ce3ce8ee8b86839fde31743aa6`.
- **AUD-I23-PAGE-01 · Low · R6, V16 · addressed.** At
  `0983592ed465ae44533e7851df300aae2176c3de`, PDF page 28 contained
  only a line of references. Shortening the [I.23 handoff](../../../foundations/EFFECTS.md)
  kept the references on page 27. The reviewer inspected the revised
  page and checked the ownership caveats at
  `82691e19ee34541acea717f3d0b5abc47422a0a6`.

## Evidence

- [I.21–23](../../../foundations/EFFECTS.md) through `7d85e0f`.
  The reviewer reproduced diagnostic spans, tried independent edits
  and verified that each instructor test caught a fault the printed
  trace missed. Additional checks covered ten delay lengths including
  zero, isolated histories, rack routing and repeated control updates.
- [I.24–25](../../../foundations/LIBRARY.md) through `8c7df49`.
  Replayed the workspace transition, feature checks, expected
  backtrace and plot. Corrupting the delayed impulse at frame 3
  failed. An existing plot could not be overwritten.
- [I.26](../../../foundations/CAPSTONE.md) through `b094c1b`.
  A separate NumPy calculation of 72 events and 950,400 samples
  matched the original and A4 renders byte for byte. The reviewer
  checked the seven binary tests, observed a maximum delayed-mix
  residual of 1.125 PCM counts and rejected changed headers, samples,
  an unchanged cadence, a B4 ending and a modified opening.
- [Reader](../../../tools/READER.md) at `82691e1`. The reviewer
  verified 35 PDF pages, all 26 HTML contents entries, 40 internal
  links, revision-bound source paths and syntax of 78 Bash blocks.
  The revised I.26 prompt distinguishes two expected failures among
  seven tests. The first-use map introduces Box before the dynamic rack.

The independently exercised extension is limited to the local offline
path. No new human or device trial, tagged release replay, permission
decision or approval of M0a risks. See the [roadmap](../../ROADMAP.md).
Owner adjudication remains open.
