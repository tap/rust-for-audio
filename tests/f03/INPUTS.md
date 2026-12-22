# F03 · Which inputs did the Linux loader open?

**Partial evidence for [AUD-TGT-01](../../docs/audits/target/REVIEW.md).**
The [maps sample](LOADER.md) can miss a file opened and released between
stops. In a separate replay the worker opened 16 libraries and mapped the
loader cache before the start marker. No further opens, reads or file
mappings appeared in the selected calls through exit. The worker stops at
ORC definition. Target admission and generated execution remain blocked.

## Local replay

Use the trusted, stationary Debian tree from the [build](README.md#replay)
and [inventory](../../docs/audits/target/REVIEW.md#static-dependency-survey).
This requires permission to trace your own child. Keep paths, output and
traces private. Run individually in Bash from the repository root. Expect
0, 0 and six exit codes of 2. A cache update alone can invalidate the pin.

```bash
root=../llvm19/usr/lib/llvm-19
bash -n tests/f03/run.sh
INPUTS=1 bash tests/f03/run.sh "$root"
INPUTS=1 bash tests/f03/run.sh
CI=1 INPUTS=1 bash tests/f03/run.sh "$root"
LOADER=1 INPUTS=1 bash tests/f03/run.sh "$root"
TRACE=1 INPUTS=1 bash tests/f03/run.sh "$root"
LIMITS=1 INPUTS=1 bash tests/f03/run.sh "$root"
INPUTS=2 bash tests/f03/run.sh "$root"
```

1. [run.sh](run.sh) reuses the primary library, source, executable and
   prlimit pins and checks the cache, timeout and strace hashes.
   [inputs.py](inputs.py) requires the same 17-library inventory as LOADER.
   On this pinned executable the kernel loads `/lib64/ld-linux-x86-64.so.2`
   at exec. We check its resolved path separately. No worker open of that
   interpreter is expected.
2. Start strace with a 10-second timeout and 2-second kill delay. Tracer
   and child each inherit 512 MiB address space, 5 CPU seconds, no core
   and 1 MiB per regular file to accommodate the trace. Only the child
   gets the private library path. Use `-xx -y` for hex strings and
   descriptor paths, with raw read and pread64 arguments.
3. Require a single worker from execve to clean exit. Each successful
   openat must match one requested path and its descriptor target. Check
   the two private links, 14 host library names under
   `/lib/x86_64-linux-gnu` and `/etc/ld.so.cache`. Check descriptor 3
   through read, pread64, file mmap and close in the observed per-file
   sequence, including map flags. Allow startup search misses (ENOENT).
   Reject late inputs even after the completion marker. Verify both
   [write transcripts](README.md#complete-trace-replay) and match their
   bytes to the actual output files.
4. Change only captured evidence in memory. Reject wrong libc request
   and descriptor paths, a missing cache, wrong map and close paths,
   anonymous and writable-executable cache substitutions, missing,
   misdirected and extra reads, reads after each marker and differences
   in either output file.

## Observation and limits

2026-12-22 UTC, source `adde5c31bec976c4deb3ce937b7c44cea8e2e704`
on `f5eb158a58bad62dceef9734aa97baa9efcdd30e`. After sourcing
`../pr-reviews/env.sh`, all eight statuses matched. Peak RSS was 63,128 KiB.
The inventory, 17 successful opens, 16 reads, two libc preads, 61 file
mappings and 17 closes matched. All 14 controls failed as expected.

Debian 13.7 amd64, Linux 6.18.64, GCC 14.2.0, readelf 2.44, CPython
3.12.14 and prlimit 2.41.5. See [build](README.md#replay) and
[limits](LIMITS.md) for other pins and terms. See `strace --help`
(6.13) and `timeout --help` (coreutils 9.7) for flags. Debian package
copyright files list LGPL-2.1+ and GPL-3+ respectively with component
exceptions. No tools or trace files accompany the fixture.

| Compare manually | SHA-256 |
|---|---|
| run.sh | `b53947aedf8fc57b3a3816fea7f10f82a6e1e9b2446f66b20c85cc5621eb77e1` |
| inputs.py | `e21937aa6d7d3104e401973323651749975fb7936ebdb859dde5b02f9c210acb` |
| trace_check.py | `35ddca39c9fefb063007bfc810411343f9277ce18eab075f6e039d2770b59807` |

This post-run check assumes trusted roots and stable files. It cannot
prevent a load, bind bytes to an open across replacement, verify every
mapped page or detect arbitrary input channels outside the syscall filter.
The build tools, headers and other compiler inputs need separate evidence.
V14/V17 still need independently approved roots, rights, installed replay
and the [remaining target checks](../../docs/audits/target/REVIEW.md#admission-blockers).
No other mode, Rust, book, timing, hardware or packaging trial was run here.
