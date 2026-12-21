# F06 independent review · 2026-12-21 UTC

DSP, real-time and verification lenses. Read-only review of
`5b70a1a2307f6014c0865f8286308a9349c5ba6f` and independent recheck at
`02e633207e3ad7d10c3fb34a18b258347e27ff9d`. Ready for owner review as
a [failed synthetic timing screen](../../../tests/f06/README.md).

- **AUD-RT06-01 · medium · V11–12 / IV.30.** Endpoint checks allowed
  a weight of one after frame zero. `tests/f06/checks.rs:84–113` now
  checks all 64 frames in each direction including midpoint automation.
  The reviewer independently calculated that the shortened ramp would
  fail at frames 1–62 in both directions.
- **AUD-RT06-02 · low · V11 replay.** Fixed output names risked
  overwriting rejected observations. `tests/f06/run.sh:15–17,38–48`
  isolates runs and hashes the report before returning the observer's
  status. The author tested two stub statuses in a disposable copy.

Both verification findings addressed here. The reviewer checked the
saved observation, artifact digests, regenerated assembly, updated
manifest, shell syntax and whitespace. The deterministic replay produced
the same observer binary and disassembly. No independent rebuild, stub
run or timing rerun.

The maximum of 2,825,173 ns exceeds both the budget and period.
The three overruns remain unexplained individually. No allocation
instrumentation, device reliability, integrated fallback or real queue
evidence. Live admission remains closed. Owner adjudication pending.
