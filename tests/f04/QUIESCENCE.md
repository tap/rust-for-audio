# F04 · Can generation B finish while A still has a reader?

Yes. In this Linux rehearsal, B released its file and mapping while A
still owed a second read. A finished that read from its own page.
**Each generation needs its own evidence of quiescence.**

This extends the [ownership model](BINDING.md) and [data seal check](SEALS.md)
with two overlapping POSIX threads. R5, IV.27–28/33, pending ADR 0007
and V10/V14 receive partial evidence. Keep [AUD-TGT-03](../../docs/audits/target/REVIEW.md#admission-blockers)
open. Generated calls and code unloading remain disabled.

## What orders the accesses?

The [C17 probe](quiescence.c) runs one controller and at most one reader
per owner. The controller prepares two separate 4 KiB files before
starting either reader. It writes 17 to the first byte of A and 29 to
the first byte of B, seals both against writes and resizing and maps
each read-only. Each heap state points to its own page.

1. A's reader reads the byte and posts its `entered` semaphore. The
   controller waits for this signal, replaces A with B and repeats the
   handshake for B. Each reader needs its own `resume` before the second
   read. This protocol makes no assumption about when either thread sleeps.
2. Stop by clearing the selection. Neither retired owner can accept a new
   reader. No further processing request is necessary. Resume B, join its
   reader and verify the returned state pointer and both bytes.
3. Destroy B's semaphores and free its state. A finalizer reads the
   still-mapped byte into a receipt. Compare the descriptor's device and
   inode with B's original pair before closing it. Unmap that page and
   require `mincore` on the saved page address to fail with `ENOMEM`.
   This last observation assumes no address reuse during the check.
4. Try to destroy A's state. The controller must refuse. Resume A,
   require two reads of 17 and repeat the ordered cleanup for A.

Only the controller changes the owner records. It leaves each reader's
byte fields alone until [join](https://man7.org/linux/man-pages/man3/pthread_join.3.html).
The volatile loads exercise the data view. Synchronization comes from
[thread creation, semaphores and join](https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap04.html#tag_04_15_02).
See [file identity](https://man7.org/linux/man-pages/man2/stat.2.html)
and [the mapping check](https://man7.org/linux/man-pages/man2/mincore.2.html).

## Local replay

2026-12-22 UTC · `3eed85043e9027ef86d6eb6200417256a4a7f45e`
on `52c9b3b2dc884854e1fc68696e3a328044d8761e`. Debian 13.7,
Linux 6.18.64 x86-64, glibc 2.41-12+deb13u4, linux-libc-dev 6.12.117-1,
GCC 14.2.0-19 including libasan8 and libubsan1, binutils 2.44-3, Bash
5.2.37, coreutils 9.7, sed 4.9, diffutils 3.10 and CPython 3.12.14.
See Debian package copyright files for local tool terms. No downloads.
From the repository root, use Bash on a trusted host. Here Python came
from `source ../pr-reviews/env.sh`. Run each command separately.

```bash
bash -n tests/f04/quiescence.sh
bash tests/f04/quiescence.sh
CI=true bash tests/f04/quiescence.sh
bash tests/f04/quiescence.sh extra
python -ISB tests/f04/lifetime.py
python -ISB tests/f04/preflight.py
bash tests/f04/seals.sh
```

Expected and observed exit codes were 0, 0, 2, 2, 0, 0 and 0. Six model
tests, four preflight tests and the seal replay passed. The [runner](quiescence.sh)
requires 20 separate successes in the order below with empty stderr.
Each worker gets a five-second timeout and one-second kill delay.
These bounds exclude compilation. Each run repeats one fixed ordering.

```text
released 29
released 17
F04 stop complete
```

The controller also rejects premature joins, repeated admission,
missing steps and duplicate cleanup. Each temporary source variant
below exited 1 with empty stdout and the indicated failure reason.

| Mutation | Reason |
|---|---|
| Give both owners ID 17 | duplicate identity |
| Swap the descriptors after stop | wrong file |
| Ask B to drain under A's ID | join order |
| Bind B's reader to A's mapping | reader bytes |
| Skip state destruction | finalize order |

**AUD-TGT-QUIET-01.** Both closes could succeed even if each owner
closed the other's descriptor. The added identity check catches this
before a wrong close. These variants end the disposable process on
failure. They demonstrate detection only. Compare these SHA-256 values
with the local runner's output.

| Item | SHA-256 |
|---|---|
| quiescence.sh | `692bf16e4b231a996c5980c37d6ebff5b7bdc908106cf71ec67c1da235919e54` |
| quiescence.c | `fe52b38901bf131dbf3d22eb8076b23f60ae712f5d2951be32e5975747afdc4d` |
| quiescence | `3a123170a49a2d4a0b09dc9a49d596a8924ff217760d2d2d9da863d25bf4e92d` |

## Additional instrumentation and limits

```bash
(
set -eu
umask 077
ulimit -c 0
work=$(mktemp -d /tmp/f04-check.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
cp tests/f04/quiescence.c "$work/"
cd "$work"
env -i PATH=/usr/bin:/bin TMPDIR="$work" gcc -std=c17 -O1 -pthread \
    -fno-omit-frame-pointer -fsanitize=address,undefined -fno-sanitize-recover=all \
    quiescence.c -o checked
sha256sum checked
env -i ASAN_OPTIONS=detect_leaks=1 /usr/bin/timeout -k 1 5 ./checked 2>err
test ! -s err
)
```

The sandboxed run exited 1 with a LeakSanitizer fatal error. On a local
replay with permission for LeakSanitizer to inspect the process, the
same instrumented binary emitted the three lines above and exited 0
with empty stderr. Its SHA-256 was
`80be5f91dc86a11fbfbdbd4bc3f376866cc375bca728d05abe2bfd20fb18129e`.

This fixture exercises one schedule with two data pages. Blocking and
allocation make it unsuitable for a callback. No race detector, exhaustive
ordering proof, failure recovery, ORC finalizer, executable memory policy,
actual kernel, device, latency measurement or installed package trial.
The book and Rust workspace checks are outside this local experiment.
