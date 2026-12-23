# F03 · Which headers built the compiler worker?

Adding a wrapper header left the final macro table unchanged. The new
search directory and dependency both gave it away. This checks the
GCC build of the [definition-only worker](../probe.cpp). The worker
never runs here. Its own embedded Clang inputs and [runtime file
traffic](../INPUTS.md) are separate questions.

Partial evidence for R5, IV.17/20/33, V14/V17 and pending ADR 0006.
[AUD-TGT-01](../../../docs/audits/target/REVIEW.md#admission-blockers)
remains open. Keep generated calls disabled.

See the [host link replay](LINK.md) for the startup objects and a
search change that left both worker bytes and linker file names intact.

## Replay

Start in Bash at the repository root. Use the trusted, stationary
[Debian LLVM/Clang tree](../README.md#replay) outside host `/usr`,
with its extracted directory structure intact. The resolved path
allows ASCII letters, digits, slash, period, underscore and hyphen.
Use CPython 3.12.14 as `python`. Keep any diagnostic output local.
Run separately and expect statuses 0, 2, 2, 2 and 1.

```bash
root=../llvm19/usr/lib/llvm-19
python -ISB tests/f03/provenance/check.py "$root"
python -ISB tests/f03/provenance/check.py
CI=1 python -ISB tests/f03/provenance/check.py "$root"
python -ISB tests/f03/provenance/check.py "$root" extra
python -ISB tests/f03/provenance/check.py "$root/include"
```

The [checker](check.py) creates a private temporary directory and
verifies the resolved names and SHA-256 digests of the GCC driver,
C++ frontend, copied source and both primary shared libraries. It uses
the same C++17 host settings as [run.sh](../run.sh) with extra
[GCC dependency options](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Preprocessor-Options.html)
and [verbose output](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Overall-Options.html).

1. Preprocess with `-E -dM`. Check the exact final macro output and
   the ordered dependencies from `-MD`, including system headers.
   Exclude the pinned main source from the header list. Replace the
   staged `usr/` prefix with `stage/` and retain absolute host paths.
   Hash the UTF-8 names, one LF after each. Require canonical paths,
   then hash the concatenation of the raw 32-byte file digests in
   the same order.
2. Preprocess again with an extra directory at the front. A private
   [wrapper](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/cpp/Wrapper-Headers.html)
   for `clang/Basic/Version.h` delegates via `#include_next`. Require
   the macro hash to stay equal and both the search order and header
   list checks to fail independently. Also reject one replaced file
   digest and one added macro in memory.
3. Compile and link without the wrapper directory on the search path.
   Require the same header list and the pinned worker bytes. For both
   normal passes compare the eight reported include directories and
   the respective `cc1plus` command, allowing a variable private path
   and temporary assembly name. In copies of the evidence, reject an
   end marker moved before the search list (AUD-TGT-PROV-01) and a
   change from `-march=x86-64` to `-march=native`.

## Results and limits

2026-12-22 UTC, `6c5e35059c51b5681587b7ce2c4473be461f73f0`
on `52c9b3b2dc884854e1fc68696e3a328044d8761e`. Debian 13.7 amd64,
Linux 6.18.64, Bash 5.2.37, G++ and libstdc++ headers 14.2.0-19,
binutils 2.44-3, glibc headers 2.41-12+deb13u4, linux-libc-dev
6.12.117-1, Debian LLVM/Clang 1:19.1.7-3+b1. GCC verbose output
warned of MPFR headers 4.2.1 and runtime 4.2.2. See Debian package
copyright files for terms, including the GCC Runtime Library Exception
where applicable, and the [Python license](https://docs.python.org/3.12/license.html).
No downloads or redistribution.

Local setup used `source ../pr-reviews/env.sh`. All five statuses
matched. Both normal passes reported 785 headers, 498 from the staged
tree and 287 from the host. The final macro output had 3,243 lines.
All six negative checks rejected the intended change. The worker
matched the [previous build](../README.md#boundary-replay).
SHA-256 of `check.py` was
`55161b0664a38473b9994e9b2c0631818682df1aaa0a16a9b2b8c3ed0d054bb2`.

These pins come from a local development run. They cannot authenticate
the supplied roots or prove which bytes GCC read across file changes.
GCC's dependency rule omits original symlink chains and need not cover
every input. A separate final macro dump misses intermediate definitions.
Build resource limits, compiler libraries, assembler, linker, startup
objects, installed replay, rights and independent input approval remain
open. No embedded compilation, generated-code mapping, Rust, audio, hardware
or release trial here.
