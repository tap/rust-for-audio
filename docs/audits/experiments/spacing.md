# F06 callback spacing review

2026-12-23 UTC · Independent DSP and verification review · II.11, F06, V11–12

**Ready for owner review of exploratory pacing only.** No new defect
found in `6651782ff43558b212543e488a12a8325fe6f22a` relative to
`9260f699388d45d1e11ebb7f939d379a2d1b93a5`. The prior timing rejection
stands. Live admission remains closed.

Paths below are relative to `tests/f06/lab`.

- `src/main.rs:81–128,206–220` reuses the host entry reading on a serial
  mutable callback. The extra timestamp and row slot are preallocated.
  The interval store precedes the release count, acquired before export.
  No additional clock call, loop, allocation, lock or I/O in the change.
  Work includes spacing arithmetic but ends before validation and count
  publication. Entry spacing alone cannot establish physical delivery.
- `src/main.rs:43–48,158–170,231–250` retains the timeout latch before
  teardown. In a disposable optimized test harness, setting the previous
  entry 60 s ahead produced zero on row two. The Rust producer alone
  does not reject this clock anomaly. The required reader rejects it
  at `observe.py:32–54`. A call after the count reached 20,000 remained
  silent without advancing the count or timestamp. An expired deadline
  with a full count and a poll with zero completions both latched failure.
- `observe.py:55–67,94–103` agreed with an independent Python
  `Fraction(64 * 10**9, 48000)` oracle for a release rehearsal and a
  synthetic 20,000-row CSV. Repeating 101, 666666, 666667, 2666666,
  2666667 and 10000000 ns from the second row produced 6,667 short
  and 6,666 long intervals over 55,550,334,512 ns. Work of 101 ns except
  666667 ns on the last row gave exactly one headroom violation and zero
  period overruns. Equality with preceding work is valid. All 20 negative
  controls failed parsing as expected, including a nonzero first gap,
  zero or overlapping final gap, malformed decimals, overflow, broken
  quoting, extra and missing rows, and zero final work.

Linux 6.18.64 x86-64, Rust/Cargo 1.88.0, rustfmt 1.8.0, Clippy 0.1.88,
CPython 3.12.14, default features, cached locked inputs. All passed
with three Rust tests per profile, seven tests per Python suite and
20,000 rehearsal calls.

```bash
export CARGO_TARGET_DIR="$(mktemp -d)" CARGO_INCREMENTAL=0 CARGO_PROFILE_DEV_DEBUG=0
cargo fmt --all -- --check
cargo check --workspace --all-targets --locked --offline
cargo clippy --all-targets --locked --offline -- -D warnings
cargo test --locked --offline
cargo test --release --locked --offline
cargo build --release --locked --offline
python3 -B test_observe.py -v
python3 -B ../test_validate.py -v
python3 -B observe.py rehearse
```

Additional probes used `python3 -B -` with `observe.summarize` and the
release binary's `rehearse` output, and `rustc --edition=2024 --test -O -`
with two temporary tests appended to the unchanged source and Cargo's
generated `work.rs`. No device feature build, audio device, native macOS
or Windows run, driver teardown proof or allocation instrumentation.
The limits in `README.md` under “Interpret the results” still apply.
