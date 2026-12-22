# F04 · Does a read-only view mean the data can no longer change?

**No.** In this Linux experiment the original writer was unmapped and
its file descriptor closed. A second shared writer changed the byte seen
by a read-only view even after new shared writers were forbidden.

This is a data-only check for [AUD-TGT-03](../../docs/audits/target/REVIEW.md#admission-blockers),
R5, IV.21/27/33 and V14. Keep generated calls disabled. The experiment
uses neither a code loader nor an executable mapping.

## What distinguishes the two protections?

In the [probe](seals.c), the process rejects implicit execution on read
and requires a 4 KiB page. It creates a Linux anonymous file with
`MFD_NOEXEC_SEAL`, checks the file execute bits are clear and checks
`F_SEAL_EXEC`. That check covers the file mode. It establishes no
general rule about executable mappings.

1. Write through one of two shared mappings. Confirm the other sees the
   change from a to b. Unmap the original and close its descriptor.
2. Set `F_SEAL_FUTURE_WRITE`. A new shared writer and a direct file write
   must both fail with EPERM. Map a read-only view. The existing writer
   must still change b to c under that reader. Require `F_SEAL_WRITE`
   to fail with EBUSY and remain unset.
3. Release the last writer. Require write, grow, shrink and seal-set
   restrictions together. Read the seals back. Repeat both denials and
   reject resizing in either direction. Trying to restore write access
   on the read-only view must fail with EACCES.
4. Close the last descriptor. The reader must still see c. Explicitly
   unmap the reader. Closing a descriptor alone cannot demonstrate that
   all consumers have finished.

See [Linux file seals](https://man7.org/linux/man-pages/man2/F_GET_SEALS.2const.html),
[the kernel description of non-executable memfd files](https://docs.kernel.org/userspace-api/mfd_noexec.html)
and [shared mapping lifetime](https://man7.org/linux/man-pages/man2/mmap.2.html).
Volatile byte accesses in this single-threaded fixture provide no
synchronization between threads.

## Local replay

From the repository root in Bash run the commands separately. Use a
trusted local machine and keep all temporary products private. The
[runner](seals.sh) checks the success record, exit codes and diagnostics
and removes its temporary directory on exit.

```bash
bash -n tests/f04/seals.sh
bash tests/f04/seals.sh
CI=true bash tests/f04/seals.sh
bash tests/f04/seals.sh extra
python -ISB tests/f04/lifetime.py
python -ISB tests/f04/preflight.py
```

Expected statuses in order are 0, 0, 2, 2, 0 and 0. Missing platform
support is a failed replay. No weaker protection is substituted.

The runner also builds three private variants. Retaining the second
writer must stop the combined seal request with EBUSY. Retaining it
and adding an invalid flag must stop at a different error. Omitting
`F_SEAL_WRITE` from the final request must fail the seal readback.
Each variant must exit 1 with only its own diagnostic.

## Observation and limits

2026-12-22 UTC, `76f087c44fec96ad915c732848e99711900eee71` on
`f5eb158a58bad62dceef9734aa97baa9efcdd30e`. Debian 13.7 x86-64,
Linux 6.18.64, linux-libc-dev 6.12.117-1, GCC 14.2.0-19, glibc
2.41-12+deb13u4, binutils 2.44-3, Bash 5.2.37, GNU coreutils 9.7,
sed 4.9, diffutils 3.10 and CPython 3.12.14. See Debian package
copyright files for local tool terms. No new dependencies or downloads.

All statuses matched, including the three variant failures. Six lifetime
and four preflight tests passed. Compare the printed SHA-256 digests
locally with this record.

| File | SHA-256 |
|---|---|
| seals.sh | `bc424bb7a911c36ce7c1ea05eac1ddb03ae863026c6e69b4a3f920ac720f089e` |
| seals.c | `19d25fbdcd08cc6f760980c13f1cc224ee1ec9dd4aa7312a19d10268865014e8` |
| seals | `903393c288be421d36fea925f560c135e558a2d66bfc75d4b03aa59b0eac5184` |

These results concern shared updates to one file. No test of private
copies, multiple processes, executable page transitions, actual code
lifetime, audio, real-time operation, package installation or release.
The [symbolic ownership model](BINDING.md) still needs independent
evidence for every actual backend.
