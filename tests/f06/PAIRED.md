# F06 · Shared-host timing protocol

**V11–12, exploratory only.** Does the fixed synthetic screen exceed its
headroom limit with and without added CPU work? Preserve the
[original rejection](README.md#first-observation--rejected-for-headroom).
Even eight clean runs cannot qualify a device or admit a live path.

## Freeze before observing

Use the unchanged [profile](README.md#predeclared-profile), release observer
and existing tests. Build once. Run four adjacent pairs in order **AB BA
AB BA**. Pause 250 ms before each trial. A adds no workers. B starts two
isolated Python processes, waits for both readiness messages, then waits
50 ms before launching the observer. Each worker sums integers 0 through
9,999 repeatedly until terminated after that trial or until its own
two-second monotonic deadline. No affinity, priority or scheduler edits.
No retries, early stop on timing failure, outlier removal or pooling tails.

Each trial runs a fresh optimized process with no callback warm-up and
1,000 empty timer pairs. Keep first use, all 20,000 calls, 10,000 completed
fades and eight applied events per call. Above 666,666 ns rejects that
run, above 1,333,333 ns counts a full-period overrun. Report each maximum,
tail counts and the signed B minus A difference in maximum within each
pair. Retain the observer's complete summaries including fade and clock
tails. No subtraction of timer overhead. Treat a missing or inconsistent
report, unexpected status or inactive worker as incomplete evidence.

## Replay

From repository root on Linux x86_64 with cgroup v2 at the namespace
root, readable procfs scheduling counters, GNU coreutils, Python 3.12
standard library and the [F06 build tools](README.md#replay):

1. Run `bash tests/f06/run.sh --check`. Use the fresh printed directory
   as `dir`. Verify `sha256sum --check "$dir/SHA256SUMS"`.
2. Run `python3 tests/f06/paired.py "$dir"`. Record the status immediately.
   The runner checks the build manifest, refuses to reuse its output
   directory and retains every attempt under `$dir/paired/`. Exit 2
   propagates a timing rejection after all trials. Other nonzero statuses
   indicate failure to collect the series. Exit 0 means all observers
   returned success. Review raw summaries against the profile separately.
3. Check `sha256sum --check "$dir/paired/SHA256SUMS"` even on timing
   rejection. Keep the build, both manifests and all trial logs. Record
   the tool versions, host constraints and other known loads.

## Attribution limits

[paired.py](paired.py) measures monotonic time around process launch and
wait. Child resource usage deltas record user and system CPU time and
voluntary and involuntary context switches. Only the observer is reaped
in that window. These include startup, stimulus, sorting and reporting.
Bracket the process separately with cgroup `cpu.stat` usage, period and
throttling deltas and each worker's `/proc/PID/schedstat` CPU delta.
Require both workers alive with positive accounted CPU progress in B.
These broader windows include sampling overhead. Worker progress does
not establish exact overlap with a callback.

The shared cgroup includes unrelated activity such as concurrent builds.
No quiet baseline, independent samples, fixed CPU placement or causal
attribution of any individual delay is assumed. Device underruns and
allocator counts in this binary stay unknown. See the separate
[allocator probe](allocation/README.md) and [device proposal](DEVICE.md).

Counter references: [Python resource](https://docs.python.org/3.12/library/resource.html),
[Linux cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html)
and [task scheduling statistics](https://docs.kernel.org/scheduler/sched-stats.html).

## One series · 2026-12-21 UTC

**Seven of eight runs failed headroom.** Keep this profile excluded.
[All eight reports and host record](paired-observation/) are preserved
from the single series at `a14e7bd66712ef5608a4aab50196e0813fdb46b6`.
No retries. The two count columns per condition give callbacks above
the work limit and above the full period, respectively.

| Pair | A max ns | Above limit | Overruns | B max ns | Above limit | Overruns | B − A max ns |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3,229,176 | 5 | 4 | 1,570,664 | 3 | 1 | −1,658,512 |
| 2 | 144,292 | 0 | 0 | 1,845,230 | 5 | 1 | +1,700,938 |
| 3 | 2,435,974 | 2 | 2 | 2,892,573 | 3 | 1 | +456,599 |
| 4 | 828,865 | 1 | 0 | 6,022,752 | 6 | 4 | +5,193,887 |

Only 4B recorded a throttled period (95,682 µs cgroup delta, 15
involuntary process switches). Six rejections occurred without any
recorded throttle increment. In 1B and 3B each worker's accounted CPU
delta exceeded the narrower observer wall time. Sampling windows and
accounting granularity differ. Avoid utilization estimates and causal
claims. Unrelated build activity on this shared host was uncontrolled.

Debian 13, Linux 6.18.64, reported Xeon Platinum 8573C, CPUs 0–2,
quota 200000/100000. Python 3.12.14, rustc 1.88.0 (6b00bc388, LLVM
20.1.5), rustfmt 1.8.0-stable, Clippy 0.1.88 and GNU objdump 2.44.
Ran steps 1–3 above with `dir=target/f06/run.Rr6vQY4Z`. Formatting,
lint, six tests per build and the leaf check passed. Binary and assembly
hashes matched the original. The series returned 2. Both manifests
verified (5 and 11 entries). Paired manifest SHA-256
`fe2bb8d7a787cad6ae43ae4a001daaabe8045399d9fdae746d1f0f3e620889ea`.
`python3 tests/f06/test_validate.py -v` passed seven report tests.

### AUD-RT06-PAIR-01 · post-run consistency check

The frozen runner checks a verdict marker. That alone could accept a
truncated or contradictory report. After capture, run
`python3 tests/f06/check_pairs.py "$dir/paired"` as a separate check.
It checks profile, event counts, first use, tail ranks against threshold
counts, fade subset counts, worker progress and one matching verdict
and status. Success covers these checks only. Individual samples,
provenance and timing acceptance require separate evidence.

The check passed on all eight originals and the archived copies via
`python3 tests/f06/check_pairs.py tests/f06/paired-observation`.
`python3 tests/f06/test_check_pairs.py -v` passed two intact cases
and rejected eleven damaged logs including a lone success marker
and conflicting verdicts. No further timing run.

### AUD-RT06-PAIR-02 · first use and the fade maximum

Changing 3B's first call to 2,000,000 ns would require two distinct
fade overruns, including its 2,892,573 ns maximum. Only one was recorded.
The post-check now rejects that mutation and requires a non-fade excess
when the overall maximum exceeds both a threshold and the fade maximum.
Replayed the same offline checks above. All eight reports passed, with
three intact cases and twelve damaged cases in the control test.
