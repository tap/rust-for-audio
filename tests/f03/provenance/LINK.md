# F03 · Can identical worker bytes hide a changed link search?

Yes. An empty extra search directory left both the worker and the
linker's file list unchanged. GCC reported the extra directory in its
link command. Adding a symlink to a real startup object in that
directory then changed one file name. Both links still produced the
original worker digest.

This is a local build observation for R5, IV.17/20/33, V14/V17 and
pending ADR 0006. It extends the [GCC header replay](README.md) for the
[definition-only worker](../probe.cpp). **No worker launch or generated
call.** [AUD-TGT-01](../../../docs/audits/target/REVIEW.md#admission-blockers)
remains open.

## Replay

Use the same trusted, stationary [staged tree](../README.md#replay) and
[host prerequisites](README.md#replay). From the repository root run
separately in Bash with CPython 3.12.14 as `python`. Keep all diagnostics
local. Expect statuses 0, 2, 2, 2, 1 and 0.

```bash
root=../llvm19/usr/lib/llvm-19
sha256sum tests/f03/provenance/{check,link}.py
python -ISB tests/f03/provenance/link.py
CI=true python -ISB tests/f03/provenance/link.py "$root"
python -ISB tests/f03/provenance/link.py "$root" extra
python -ISB tests/f03/provenance/link.py "$root/include"
python -ISB tests/f03/provenance/link.py "$root"
```

1. The [checker](link.py) pins the existing build checker, assembler,
   linker, collect2, LTO plugin and wrapper by SHA-256. It repeats the
   full earlier replay in a private temporary directory. Then it builds
   `probe.o` separately with the same GCC helper and `-c`, checking the
   search roots, header names and object digest before linking.
2. Link that object and the same two libraries with
   `g++ -march=x86-64 -v -Wl,-t`. Require a single verbose collect2
   command with the pinned digest, replacing only the random temporary
   resolution path with `RESOLUTION`. Keep the leading space and final LF.
   Pin the complete [GNU ld trace](https://sourceware.org/binutils/docs-2.44/ld/Options.html)
   before using its paths. Keep order and repeats. Check two more
   SHA-256 values over the resolved paths and the lowercase hex file
   digests, respectively, one LF per row. Replace the staged `usr/`
   prefix with `stage/` and the temporary directory prefix with `work/`.
3. Repeat the link with [GCC's prefix option](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Directory-Options.html)
   `-Bstartup/` pointing at a new empty directory. Require the original
   trace and reject the changed command. Removing just `-Lstartup`
   from the reported collect2 arguments must restore the command digest.
4. In that directory add only a symlink to the host GCC 14
   `crtbeginS.o`. Repeat with the same prefix. Require the same device
   and inode and exactly one spelling change in the trace. Reject the
   command and the raw trace independently. Require the original worker
   digest for all three links.
5. Reject a truncated trace, an extra row and a repeated command. After
   the last link, keep the original trace and redirect the private
   object through a symlink. Require a resolved-path failure. Restore
   the regular object, flip one byte and require a content failure.
   Neither substitution goes to the linker.

## Observations and limits

2026-12-23 UTC, `43102004e1ecdb2928077508a866d38e9e12b640` on
`9260f699388d45d1e11ebb7f939d379a2d1b93a5`. Debian 13.7 amd64,
Linux 6.18.64, Bash 5.2.37, G++ and libstdc++ headers 14.2.0-19,
binutils 2.44-3, libc6-dev 2.41-12+deb13u4, linux-libc-dev 6.12.117-1
and LLVM/Clang 1:19.1.7-3+b1. Local setup selected
the pinned Python on PATH. See Debian package copyright files,
the [previous tool notes](README.md#results-and-limits) and
[Python terms](https://docs.python.org/3.12/license.html). No downloads
or redistribution.

| Input or result | SHA-256 |
|---|---|
| link.py | `70efc11f8de69fc540d05798d4e6c5c1f31c99ede5b75949f5ad06f75839d30d` |
| check.py | `55161b0664a38473b9994e9b2c0631818682df1aaa0a16a9b2b8c3ed0d054bb2` |
| probe.o | `63bc68e987dea30a2d20cc147487528ccce68f1dd8c1a755c38f3c8fb06a4787` |
| worker | `57c35b1c3767e50da029f877b4071db93821fadda38787bc1c6fa64efb800e8f` |

All six statuses matched. The original checks passed for 785 headers,
3,243 macro lines and six controls. Both changed links and all five
additional controls failed at their intended checks. The 27 rows covered 19 distinct resolved files including five startup
and termination objects, the worker object, linker scripts, archives,
shared libraries and the interpreter. Repeated archive rows count
separately. A trace row alone cannot establish which archive members
contributed to the executable.

These pins are local author observations. The linker has already read
its inputs when the checker sees the trace. Files can change between
use and inspection. This cannot verify every symlink hop, tool actually
executed, dynamic dependency, attempted search or file read. Independent
trust in the toolchain, input roots and rights, installed replay, real
entry ownership, permissions and lifetime still need review. No ORC
materialization, Rust, book, hardware, packaging or release checks here.
