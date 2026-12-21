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
