# F04 · Linux denies the request to execute a data page

**Native execution remains excluded.** This V14 experiment addresses the
denial case in [F04](../../docs/FEASIBILITY.md#f04--target-and-package).
It uses an intentional syscall denial in a disposable process. A policy for
an actual JIT or installed target still needs separate review.

## Prediction and replay

Use a private local checkout on Debian 13.7 x86-64 with readable procfs,
4 KiB pages, Linux seccomp filtering and permission to trace a child.
No device, root access, LLVM, Catenae or network required. Keep the trace
local. From the repository root run the following separately.

```bash
bash -n tests/f04/denial.sh
bash tests/f04/denial.sh
CI=1 bash tests/f04/denial.sh
bash tests/f04/denial.sh extra
python -ISB tests/f04/preflight.py
```

Expect 0, 0, 2, 2 and 0. The [runner](denial.sh) creates a private
temporary directory, builds with GCC C17 at -O2 and immediate binding,
then traces a single new process in an empty environment. Review the
three printed digests. The runner removes the build and trace on exit.

1. The [probe](denial.c) checks the process
   [personality](https://man7.org/linux/man-pages/man2/personality.2.html)
   before mapping. Reject a failed query or implicit execution on read.
   Write a single data byte, remove write permission and inspect the
   page's [mapping](https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html).
2. Set no-new-privileges. Add a [seccomp filter](https://docs.kernel.org/userspace-api/seccomp_filter.html)
   returning EACCES for every ordinary
   [mprotect](https://man7.org/linux/man-pages/man2/mprotect.2.html) request
   by this process. Require denial on a repeat of the read-only request
   before requesting read and execute. Require the same error, unchanged
   read-only mapping and intact data. There is no retry, generated code,
   entry lookup, function pointer or publication path.
3. Unmap the page. Require [mincore](https://man7.org/linux/man-pages/man2/mincore.2.html)
   to fail with ENOMEM at that address. The system call trace must match
   the ten expected events from the start marker through completion on
   the same page. Reject four edited traces with a missing execute
   request, wrong error, missing unmap or a distinct, aligned hexadecimal page address.

## Observation

2026-12-21 UTC, `7b6b68f545a65a0ae2a8f9ff47be9503d5224799`. Linux
6.18.64, GCC 14.2.0-19, binutils 2.44-3, glibc 2.41, linux-libc-dev
6.12.117-1, strace 6.13, Bash 5.2.37, mawk 1.3.4.20250131, sed 4.9,
coreutils 9.7 and CPython 3.12.14. Local system prerequisites only.
See Debian package copyright files under `/usr/share/doc` for terms.

All five statuses matched. After review the fourth trace control changed
from a malformed address to a valid, different address. The traced run
and syntax and guard checks passed again at
`1abcf21dd0fa7069c69704a8a3386500665e8ce4`. Digests below are for that
revision. The probe and its binary were unchanged.

The original sandbox denied tracing a child.
The untraced probe passed there. The local traced replay outside that
sandbox passed with the added deny filter. The data page went from
private read/write to read-only and stayed read-only after EACCES.
Cleanup, all four altered trace checks and the existing three preflight
tests including 26 synthetic target denials passed.

| Input or local build | SHA-256 |
|---|---|
| denial.c | `cb8efa1186040f9127bfa4f13b6826ce3fa3c4b6fcbf2a535e5e54f11aee5aaa` |
| denial.sh | `d51c705e8fed8f258c32f628bbbbdb8b656246cf31ed4b5e9391af66f62e8f1f` |
| executable | `d4846b1ce5cb04833e182a654c7895700a5741ed8265d2aca2a76bf27191fcf3` |

The filter is a fault injector for this fixed syscall and ABI. It supplies
no general containment. The trace covers selected syscalls after startup
on one strace format. Permission samples cannot exclude aliases or prove
continuous write exclusion. No successful executable transition, ORC
integration, target approval, device, release, Rust or book trial ran here.
F03, F04 and V17 remain open.
