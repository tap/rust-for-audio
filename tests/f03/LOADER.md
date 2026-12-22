# F03 · Which libraries were mapped in the compiler worker?

**Partial evidence for [AUD-TGT-01](../../docs/audits/target/REVIEW.md).**
A Linux sample can check whether the 17 predicted libraries and the
definition-only worker account for the file mappings seen at one stop.
Target admission stays blocked. No generated entry is linked or called.

## Local replay

Use the [F03 prerequisites](README.md#replay) and the
[static inventory](../../docs/audits/target/REVIEW.md#static-dependency-survey).
Use trusted stationary files and allow the parent to read its own child's
procfs maps. Keep paths, logs and products private. Run separately in
Bash from the repository root. Expect 0, 0 and five exit codes of 2.

```bash
root=../llvm19/usr/lib/llvm-19
bash -n tests/f03/run.sh
LOADER=1 bash tests/f03/run.sh "$root"
LOADER=1 bash tests/f03/run.sh
CI=1 LOADER=1 bash tests/f03/run.sh "$root"
LIMITS=1 LOADER=1 bash tests/f03/run.sh "$root"
TRACE=1 LOADER=1 bash tests/f03/run.sh "$root"
LOADER=2 bash tests/f03/run.sh "$root"
```

1. [run.sh](run.sh) checks the existing primary library, source,
   prlimit and executable pins in a fresh private build. Before worker
   launch, [loader.py](loader.py) requires the static survey's exact
   SHA-256 over canonical filenames, content hashes and ELF metadata.
   It uses the supplied LLVM tree's adjacent Debian library directory
   for Clang and `/usr/lib/x86_64-linux-gnu` for the other 16 files.
2. Apply the [child limits](LIMITS.md) and use the same empty environment
   plus the private library directory. After reading the flushed start
   marker, send SIGSTOP and confirm the stop with
   [waitid](https://man7.org/linux/man-pages/man2/waitid.2.html).
   Read [maps](https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html)
   before resuming. Require exact paths, devices and inodes for all
   file mappings and an executable mapping for every expected file.
   Reject simultaneous write and execute on a mapping. Only the kernel
   vDSO and vsyscall labels may be executable without a file inode.
3. Resume only on a match. Require completion within the 10 second
   observation window and verify both transcript pins. The trusted worker
   writes 1,444 bytes to stdout in the recorded run. Read the remaining
   short pipe output after exit. An overfull pipe or missed stop fails
   the trial. Clean up an unfinished child in the parent on error.
4. Alter only the evidence for the liblzma dependency. Reject a wrong
   digest, path, inode, device, writable executable permission and missing
   library. Reject an added anonymous executable row. Finally run a second
   unchanged child against a deliberately wrong expected path for liblzma.
   Require a mapping rejection before resume and no remaining child.

## Scope

The trusted operator selects the staging tree. Another trusted tree with
the same layout and bytes could match. Absolute paths, devices and inodes
are compared locally at run time. The static digest cannot approve a root.
The build, dynamic loading and initializers precede the stop. The frontend
might have started. This observation neither prevents an initial load nor
detects all transient reads, later loads, file replacement or writable
aliases. A failed worker supplies no accepted evidence. The fixture has
no publication operation.

For V14/V17 still require independently trusted roots, build inputs,
actual dependency reads throughout startup and execution, approved rights
and a clean installed replay. The [other blockers](../../docs/audits/target/REVIEW.md#admission-blockers)
on entry identity, floating-point state and memory lifetime remain open.

## Observation

2026-12-21 UTC, source `01e332ff81cdd13cc39745394c4e2ce71b9aef23`
on `36980427c5b1ce0668808f87d10b9e02368d22f5`. Local setup sourced
`../pr-reviews/env.sh`. Debian 13.7 x86-64, Linux 6.18.64, CPython
3.12.14, GNU readelf 2.44, other tools and terms as in the linked
inventory and limits replays. All seven statuses matched. The worker
and all 17 libraries matched. Both transcript checks passed with peak
RSS 61,176 KiB. All eight controls were rejected for their intended
reasons. After rejecting the second child the parent found no remaining child.
The earlier build at `49b888b` matched the same set with peak RSS
61,888 KiB before the controls were added.

| File | SHA-256 |
|---|---|
| run.sh | `e87ed1bf6e414680f56e4e146a5f37013a699f51549ec0313d5d618dae572f2a` |
| loader.py | `f5384719bd721e9a2fdab7b0c4ab29aedbb68b54ba6928a39aa334bb8b7af580` |
| inventory.py | `d36f4766f681bc35574e5c2a1cde7b2cfb5ff48484797b62c7c9951049818675` |

Compare these digests manually. The existing runner enforces the probe
and two primary library pins. No other run mode, Rust, book, device,
permission, package or timing trial was repeated in this local audit.
