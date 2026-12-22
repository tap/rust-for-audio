# I.13–16 follow-up review

2026-12-22 UTC · base [52c9b3b](https://github.com/tap/rust-for-audio/commit/52c9b3b2dc884854e1fc68696e3a328044d8761e)

**Ready for owner review of the four lessons.** Independent Rust,
C++ newcomer and DSP review of `745fd99` and
`c62c5d9b611b8b16b99cbe103248116fc6c24d56`, the
[walkthrough](../../../foundations/STATE.md) at
`874f959da316707ec224c193e1f86117d46770d0` and
[replay record](../../../foundations/REPLAY.md) at
`e467887e4873f4c5718d6c128441173f1dd54ac6`.

Two low findings affected I.15, R1/R2 and V04/V08. Both weakened
implementations passed the original tests. Both are addressed.

- **AUD-I15-LIMIT-01.** A malformed odd byte count could hide a limit
  off by one frame. [The checker](../../../foundations/verify.py)
  lines 304–321 and [the writer test](../../../foundations/answers/check_recover.rs)
  lines 13–16 exercise the 48,000-frame boundary with coherent lengths.
  Each direction must reject one extra frame.
- **AUD-I15-PEAK-01.** A signed maximum passed with the symmetric tone.
  The new input starts with +1 and −32,768 followed by silence. A
  reported peak of 1 now fails.

The reviewer carried the earlier project forward and solved all four
tasks independently. CLI checks rejected four starters and four wrong
edits. Instructor checks caught 12 further mutations. Extra cases
covered 40 oscillator phase and cut pairs, 16,384 MIDI key pairs,
24 WAV fixtures and 63 envelope partitions and offsets. Diagnostics
matched E0382 at 63:27 and 24:22 and E0004 at 13:11. All 101 local
links checked by the reviewer resolved.

Independent tests used Linux, Bash, Rust 1.88.0 and CPython 3.12.14.
The reviewer tested focused cases, leaving the complete continuous
replay to integration. No new human, device or cross-platform trial.

Owner adjudication pending. No new release or licensing decision.
