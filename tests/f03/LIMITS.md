# F03 · Resource limits for one fixed worker

**Partial V14, R5, IV.17/21/26/33, pending ADR 0006.** Can the
[definition-only probe](README.md) complete inside a fixed Linux process
budget, and can a supervisor discard a failed or incomplete trial? The
only successful result is evidence about this fixture. There is no
publish operation, code handle, graph or audio thread. Keep F04 target
admission closed.

## Local replay

Use the [F03 prerequisites](README.md#replay) in a trusted private tree.
This run used Debian 13.7 amd64, Linux 6.18.64, Xeon Platinum 8573C, Bash
5.2.37, GCC and libstdc++ 14.2.0-19, binutils 2.44-3, glibc 2.41-12+deb13u4,
coreutils 9.7, Clang and LLVM 1:19.1.7-3+b1. Additional local tools are
CPython 3.12.14 (`python` on PATH, [PSF terms](https://docs.python.org/3.12/license.html))
and util-linux 2.41.5-0+deb13u1 (see `/usr/share/doc/util-linux/copyright`
for component terms). No downloads, CI, device or packaging.

From the repository root in Bash, set the LLVM path as in F03. Only
the second command builds, once for all trials. Expect status 0 for
the first two and 2 for each remaining command run separately.

```bash
bash -n tests/f03/run.sh
LIMITS=1 bash tests/f03/run.sh ../llvm19/usr/lib/llvm-19
LIMITS=1 bash tests/f03/run.sh
CI=1 LIMITS=1 bash tests/f03/run.sh ../llvm19/usr/lib/llvm-19
TRACE=1 LIMITS=1 bash tests/f03/run.sh ../llvm19/usr/lib/llvm-19
LIMITS=2 bash tests/f03/run.sh ../llvm19/usr/lib/llvm-19
```

Only use the [runner](run.sh). It checks both existing shared library
pins, the [boundary replay](README.md#boundary-replay) source and harness
digests, and `/usr/bin/prlimit`. Compare the printed runner, supervisor
and interpreter hashes manually. Assume trusted headers, tools and
stationary files. Nothing authenticates this checkout or validates its
complete loader closure.

## Budget and checks

[limits.py](limits.py) runs one child at a time with no queued work.
Each ordinary launch uses these fixture limits, chosen before the
acceptance replay. The earlier 60 MiB peak resident set omits much of
the mapped library address space.

- [prlimit](https://man7.org/linux/man-pages/man1/prlimit.1.html) sets
  soft and hard limits before launching the probe. Allow 512 MiB virtual
  address space, 5 CPU seconds, 8,192 bytes per regular file and zero
  core file size. Capture stdout and stderr in separate temporary
  files inside the private build directory. Read at most 8,193 bytes each.
- Start a 10 second monotonic deadline before process creation. Reject
  even a successful exit first observed at or after the deadline.
  [Popen.wait](https://docs.python.org/3.12/library/subprocess.html#subprocess.Popen.wait)
  timeout triggers kill and reap before checking results or starting
  the next trial. Scheduling, process creation and cleanup can exceed
  the deadline. These limits exclude GCC and the Python parent.
- Require exit zero and exact SHA-256 matches for both streams, including
  the two intentional diagnostics, generated source and IR hashes, ORC
  collision and completion. Replace only the sole positive decimal
  peak resident set size (RSS) in KiB with `#` after range checking.
  The [supervisor](limits.py) pins both streams from the known successful
  fixed probe before the acceptance run. This trusts the probe's own
  assertions and cannot detect replay of an identical successful stream.

Require a specific loader error at 32 MiB before the probe begins.
Separately send SIGSTOP immediately after spawning and require SIGKILL
after a 250 ms deadline. This can stop the launcher itself. Neither
control demonstrates exhaustion inside Clang. Recheck the same decision
function with seven altered successful results. Reject nonzero exit,
late success, shortened diagnostics, generation substitution, truncated
or extended stdout and malformed RSS. Finish with a fresh full replay.

## Observations

2026-12-21 UTC, base `439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c` plus
the files below. Local setup sourced `../pr-reviews/env.sh` to select
the interpreter. Timings cover launch through wait, including scheduling
on a shared host. RSS comes from the probe's own Linux `getrusage`
near shutdown and includes shared pages.

| File | SHA-256 |
|---|---|
| run.sh | `cf4364080b9ec7a0c9a73de6f547f836f3b09a84c56859363a8645f494dcb6ea` |
| limits.py at full replay | `e78b77f5b15b9ddfa76a38edf99a9ad54415321c3d441d2a1b78eb5f4980f15b` |
| limits.py after interrupt fix | `090888c34e5e8013c07ceb0f35a61139cf39a0163c890bcb26da28136947fd8b` |
| python | `fa67443527ed9647f760d807e2a38f26340757123e643c4639cf273ed15d5ea7` |
| prlimit | `06275e616ca2b721482aeb564260489be3fdc6d5f86836b4a78e96485845f060` |

| Trial | Child status | Elapsed (s) | stdout / stderr bytes | Peak RSS (KiB) |
|---|---:|---:|---:|---:|
| Ordinary | 0 | 0.553 | 1,444 / 115 | 61,972 |
| 32 MiB | 127 | 0.021 | 0 / 110 | unavailable |
| Stopped | −9 | 0.277 | 0 / 0 | unavailable |
| Fresh | 0 | 0.400 | 1,444 / 115 | 61,632 |

The full replay exited 0. Both process denials and all seven altered
results were rejected. Each successful child completed the original
nine Clang starts, including the negative controls.

Shell syntax passed. The missing argument, CI and both invalid mode
controls exited 2. In a private temporary directory `scratch`, the following
source mutation exited 1 at the `probe.cpp` check before building.

```bash
scratch=$(mktemp -d /tmp/f03-pin.XXXXXXXX)
cp tests/f03/{run.sh,probe.cpp} "$scratch"
printf '\n' >> "$scratch/probe.cpp"
LIMITS=1 bash "$scratch/run.sh" ../llvm19/usr/lib/llvm-19
```

### AUD-F03-LIMIT-01 · Interrupted supervisor

Review identified that a parent-only interrupt during the timed wait
could strand a stopped child. After the full replay, move cleanup into
`finally` within the child context and test a single `KeyboardInterrupt`
with a mock process. Require stop, timed wait, kill and reap in that order
and propagation to the caller. The new check runs before the first
real child. For the focused replay, run from the same repository root.

```bash
env -i "$(command -v python)" -ISB -c 'import runpy; runpy.run_path("tests/f03/limits.py")["test_interrupt"]()'
```

With the check added to the original timeout-only cleanup, this exited 1
after just stop and timed wait. With the fix it exited 0. The real
probe measurements above precede this cleanup change.

A second full build and replay at `e649c53` on 2026-12-21 UTC used
the same command, environment and fixed supervisor digest beginning
`090888c3`. The interrupt regression passed. The normal and fresh
children exited 0 in 0.166 and 0.115 seconds with peaks of 62,672
and 61,900 KiB. The 32 MiB and stopped controls returned 127 and −9
in 0.004 and 0.251 seconds. All stream lengths matched the table.
Both denials and all seven altered results were rejected again.
Repeated interrupts, failed cleanup and sudden parent loss remain untested.

## Interpretation

This is a local process experiment. No security sandbox, descendant
control, memory reservation, allocation trace, CPU exhaustion or file
size fault test. No timing distribution or deadline guarantee. Success
in a fresh process cannot establish continuity of a live graph.
The original generated input checks still run before Clang. There is
no untrusted input, Catenae, emission of generated native code, lookup,
invocation, fallback or publication. F03/F04, V14 and V17 remain open.

The unchanged probe ran under the new supervisor. Default and trace
modes were outside this replay. No new syscall or memory protection
evidence. No Rust, textbook, device or installed target changes, so
workspace, listing, audio, release and packaging checks were skipped.
See the [independent review](../../docs/audits/experiments/isolation.md).
Owner adjudication remains pending.
