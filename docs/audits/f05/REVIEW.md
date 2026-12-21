# F05 independent review · 2026-12-21 UTC

Rust and real-time lenses, read-only. Initial verdict **revise** at
`6020a88d03a7fbc6f5aa141e40ab084fcd1f762b`. Rechecked fixes at
`f457c5bcced6f3fcbd9d1593b48cd181a0cdd823`. Ready for owner review of
the [sequential model](../../../tests/f05/README.md) only.

- **AUD-RT05-01 · medium · V10 / IV.26–28.** At revision 255, a new
  request could fail yet leave an older revision eligible to replace A.
  The fix in `tests/f05/model.rs:124–128,175–189,217–225` clears the
  desired revision and latches exhaustion. `traces.rs:113–142` tests
  both building and pending work, A's continuation and restart.
  Lines 274–306 of the model check cleanup.
- **AUD-RT05-02 · low · V08 / IV.30.** Both paths yielded zero on fade
  frame two. `tests/f05/traces.rs:194–211` now distinguishes A's 0.5
  from B's zero and checks retirement and B's subsequent 0.25. A
  lingering equal mix gives 0.25 on the second frame and fails.

Both findings addressed on this branch. The author ran the negative
controls and both builds. The independent reviewer verified the source,
hashes, evidence-only diff after `21e0c76` and whitespace. No independent
replay of Rust tests or mutants. No evidence for concurrency, actual handle
ownership, memory ordering or unloading. Owner adjudication pending.
