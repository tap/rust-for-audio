# F06 dedicated-target proposal · V11–12

**Live admission stays closed.** The [original screen](README.md#first-observation--rejected-for-headroom)
failed. Its three overruns include two completed fades. Even the largest
non-fade observation therefore exceeded the full period. The aggregate
throttle count spans the build and run. It cannot assign a cause to any
callback. Preserve the rejection and use stopped or offline processing.

This proposed follow-up tests only the fixed [workload](README.md#predeclared-profile)
on a dedicated, device-paced target. The existing Rust observer cannot
collect this evidence. The offline Python checker can detect inconsistent
records. It cannot authenticate a target, identify fabricated measurements,
establish instrument coverage or certify a deadline.

The [manual pacing lab](lab/README.md) exercises a narrower capture path.
Its raw CSV and summary cannot satisfy this protocol.

## Prepare and freeze the plan

1. Complete F05 and independent bounded-work, ownership, arithmetic and
   safety review before a device trial. Test late, stale, future and excess
   events, ordering, failure recovery and continued old output or stopped
   state separately. Rehearse device faults and controlled shutdown. Keep
   device output isolated from listeners. No live publication is authorized.
2. Use a fresh evidence directory per attempt. Before calibration, record
   the following six UTF-8 manifests. Each matching profile field holds
   the lowercase SHA-256 of the exact file bytes. Keep the files and
   verify their hashes independently. Repeat for each backend including
   any explicit reference selection. Prohibit silent backend substitution.

   | Field | Required evidence |
   |---|---|
   | target | Dedicated machine, CPU and features, OS/kernel, scheduler, affinity, power settings, quotas, floating-point mode |
   | device | Physical interface, driver and firmware, clock, stream API, negotiated mono binary32 48 kHz, fixed 64-frame buffer and fault reporting |
   | backend | Requested and observed execution identity, graph and transition code, first-use paths, migration and alignment review |
   | build | Source and input digests, locks, toolchain, features, release flags, commands, binary and disassembly hashes |
   | load | Exact stimulus, producer and consumer schedule, background workloads, launch commands and start/stop conditions |
   | instrumentation | Clock and resolution, counter sources and scope, first-use coverage, separate positive controls and trace storage bounds |

3. Freeze this version's schedule and limits before observing data. Use
   a separate calibration process for 1,000 empty monotonic clock pairs.
   Reject zero or above-budget readings. Exercise every detector with a
   known positive control off audio and record its response. Include all
   relevant runtimes and allocators. Unknown coverage blocks review.
4. Freeze an independently retained `plan.json` after calibration and before
   a fresh process starts. Use exactly the keys from [fixture()](test_validate.py)
   and [PROFILE](validate.py). Replace all test pins and samples. Supply
   distinct `calibration_id` and `run_id` as fresh 64-digit lowercase hex
   identifiers, the 1,000 raw `empty_ns` and the pinned `profile`. Record
   the plan digest, date, reviewers and run IDs outside the report. Never
   reuse a run ID or discard a failed trial.

## Capture and inspect

- Preallocate and touch all trace storage off audio. Start from reset,
  with no callback warm-up. Measure whole callback work including input
  handling, processing, telemetry, migration, acknowledgements and output.
  Keep measurement overhead in the result. No logging, I/O or waiting on
  audio. Check counters from before first entry through final return.
- Use exactly 20,000 consecutive 64-frame callbacks. Supply eight events
  at the specified offsets per block under continuous refill with one
  pending head after service. Observe nine spans, one snapshot and one
  install attempt each time. Repeat downward fade, retirement full,
  upward fade, reply full. Complete both fades with four bytes migrated
  each and defer both stalls without migration. Require 10,000 completed
  fades. Review the first occurrence of all four paths in the raw trace.
- After quiescence save `report.json` with the run ID, independently
  observed profile, counters and ordered callbacks. Use the exact field
  names and integer units in the fixture. Record actual dispositions,
  positions and durations, even on failure. Each callback's `ns` is a
  positive elapsed integer. Record unavailable counts as `"unknown"`.
  Require zero device underruns, overruns, discontinuities, lost records,
  waits, allocations, frees, resolutions, materializations and initializations.
  Keep all raw logs, including scheduling and throttle events correlated
  to the observation window. Hash artifacts separately from the plan.
- From repository root in Bash with Python 3.12 standard library run
  `python3 tests/f06/validate.py "$dir/plan.json" "$dir/report.json"`
  with `dir` set to the evidence directory. Use UTF-8 JSON up to 8 MB per
  file with unique keys. Status 2 rejects missing, malformed, mismatched,
  incomplete or excessive evidence. Any nonzero status blocks review.
  The checker recomputes nearest-rank tails, maxima and counts above
  666,666 ns and 1,333,333 ns. Reject even one headroom violation on any
  path. Status 0 indicates internal consistency only. Independently check
  freshness, hashes, execution identity, scheduling, assembly, trace
  coverage and safety. No path to live approval exists in the checker.

## Deterministic replay record

From repository root on x86_64-unknown-linux-gnu, base
`22b68269947badedc4172296d6c81e80f58a5612` with this follow-up, using
Python 3.12.14, rustc 1.88.0 (6b00bc388, LLVM 20.1.5), Clippy 0.1.88,
rustfmt 1.8.0-stable and GNU objdump 2.44.

- `python3 tests/f06/test_validate.py -v` passed seven synthetic tests
  including CLI status, missing evidence, profile substitutions, unknown
  and nonzero counters, missing transitions and both timing boundaries.
- `bash tests/f06/run.sh --check` passed formatting, lint, six debug and
  six optimized tests and the leaf check. All five entries passed
  `sha256sum --check target/f06/run.1RrxwdEw/SHA256SUMS`. Substitute the
  printed directory on replay. The observer and disassembly digests
  matched the original. The saved historical files also matched using
  `sha256sum ../f06/target/f06/{observation.txt,budget,callback.asm}`
  against the local archive in the sibling checkout.
- No timing rerun. No dedicated hardware, capture adapter, real queue,
  detector instrumentation or integrated backend exercised. Device
  counters remain unknown and independent review remains pending.

## AUD-F06-report-01 · independent test inputs

The fixture now fixes the expected profile, six pins and ten counters
independently of the checker. The omission test removes each field from
both profiles, then from the report alone. In a disposable copy, deleting
`instrumentation` from the checker's `PINS` made the following test exit 1.
The mutant accepted two profiles missing that pin (`ValueError not raised`)
and rejected intact plans in the report-only cases. The unchanged checker
passed all seven tests above with Python 3.12.14.

Replay the expected failure in Bash from the repository root.

```bash
d=$(mktemp -d)
cp tests/f06/test_validate.py "$d"
sed 's/, "instrumentation"//' tests/f06/validate.py > "$d/validate.py"
python3 "$d/test_validate.py" -v Evidence.test_missing_profile_fields
```
