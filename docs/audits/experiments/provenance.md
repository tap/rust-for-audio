# Compiler input follow-up review

2026-12-22 UTC · base [52c9b3b](https://github.com/tap/rust-for-audio/commit/52c9b3b2dc884854e1fc68696e3a328044d8761e)

**Ready for owner review of local GCC inputs.** Independent
supply-chain and verification review of `2992f4aa7392a129cc851a7c3794762bb1a51b25`,
`6c5e35059c51b5681587b7ce2c4473be461f73f0` and
[the replay](../../../tests/f03/provenance/README.md) at
`8909c5f336209f985be280db88d3ab73665c5375`.

**AUD-TGT-PROV-01 · Low · addressed.** R5, IV.17, V14.
[The checker](../../../tests/f03/provenance/check.py) accepted the
closing marker followed by the opening marker and eight expected
directories with no terminator. Lines 41–48 now require the terminator
after the opening marker. Lines 147–149 replay this failure. The reviewer
verified a valid list and six rejected variations including reversed,
missing and duplicate markers and changed roots.

From the repository root the reviewer independently used
`g++ -std=c++17 -O0 -march=x86-64 -Wall -Wextra -Werror -isystem "$root/include" -E -H -dM -MD -MF "$work/list" tests/f03/probe.cpp`
with the documented tree and a private temporary directory. GCC 14
reported 784 unique headers in the include trace. The dependency rule
added `stdc-predef.h`. All 785 paths were canonical, 498 staged and
287 host. The ordered content digest and the digest of all 3,243
macro lines matched. The reviewer checked the script hash and links.

Full build, wrapper and worker digest are author evidence. Neither
review nor replay launched the worker. The recorded MPFR header and
runtime versions differ. These observations do not authenticate the
build environment, establish complete compiler provenance or close
[AUD-TGT-01](../target/REVIEW.md#admission-blockers) under V14/V17.

Owner adjudication pending. No new release or licensing decision.
