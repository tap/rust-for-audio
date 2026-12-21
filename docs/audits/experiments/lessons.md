# Lessons follow-up review

2026-12-21 UTC · base [3698042](https://github.com/tap/rust-for-audio/commit/36980427c5b1ce0668808f87d10b9e02368d22f5)

**Ready for owner review of I.05–08.** Independent newcomer and DSP
review at `58301e0b1dcb2ca463961378e63eefb79b3048be` and
`7fac760f43dfb75387bd37ca907043962c4f66fc`.

The reviewer derived four edits from the [prompts](../../../foundations/FRAMES.md)
before comparing answers. The full offline replay confirmed the intended
E0308 at 2:21, both file creation failures, the bounds panic and every
PCM frame. A corrupt count failed. The following low findings were
addressed in [verify.py](../../../foundations/verify.py) lines 156–174.

- **AUD-I07-GATE-01.** The first sample was already zero. Shifting phase
  gave a nonzero first value and exposed a missing envelope gate.
- **AUD-I08-PEAK-01.** A signed maximum could match the absolute peak.
  The reviewer confirmed that a stronger negative sample at index 3
  separates the two calculations.

[Replay details](../../../foundations/REPLAY.md) cover x86-64 Linux
with Rust 1.88.0 and Python 3.12.14 after setup. No playback, other
platform, human pacing or publication trial. I.09–18 remain outside
this continuous replay.

Owner adjudication pending. No new release or licensing decision.
