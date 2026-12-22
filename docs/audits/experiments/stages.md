# I.17–20 follow-up review

2026-12-22 UTC · base [e673512](https://github.com/tap/rust-for-audio/commit/e67351229a16aec6300e2d6945cfe8bcc6682c83)

**Ready for owner review of I.17–20.** Independent Rust and DSP
newcomer review from `fd8508c4166df4d0e9b855434e6ba1ff8e6c3b7a`
through the [replay record](../../../foundations/REPLAY.md) at
`fd3dafa46587dada74282973ce42e701bd4751de`.

- **AUD-I19-ORDER-01 · Low · addressed.** R1/R2, V04/V08.
  Alternating the two stages for each sample produced the expected
  numerical output despite violating the whole-block requirement.
  [The instructor test](../../../foundations/answers/check_runner.rs)
  lines 19–30 now distinguishes calls 1, 2, 1, 2 from 1, 1, 2, 2.
  The reviewer confirmed the interleaved variant failed at
  `7bd63ecbf8af719d95d8ec35fe4a04a65fc4eb9c`.
- **AUD-I18-HANDOFF-01 · Low · addressed.** R1, I.15 and I.18.
  I.15 deferred the file traits. [The lesson](../../../foundations/STAGES.md)
  lines 95–101 now explains the earlier reader and writer methods.
  The reviewer checked the handoff and the iterator contract at
  `7e895fac1e2d8c71ef6286f043619f7be5c758e5`.

The reviewer solved all four tasks from their prompts and verified
E0382 at 44:17, E0046 at 9:1, E0599 at 28:20 and E0271 at 40:18.
The CLI rejected the four starters and four wrong edits. Checks
included 289 meter pairs, 1,156 pole and reset cases, 68 runner
configurations and 153 threshold and sample pairs. All 121 local
links and fragments resolved.

Separate debug and optimized checks used x86-64 Linux, Rust 1.88.0
and CPython 3.12.14. The full continuous replay is author evidence.
No new human, device or cross-platform trial.

Owner adjudication pending. No new release or licensing decision.
