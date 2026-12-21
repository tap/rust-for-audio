# Sanitizers follow-up review

2026-12-21 UTC · base [439f0a9](https://github.com/tap/rust-for-audio/commit/439f0a9af0f6a04624bbd04bf5f77a7e1ce26d5c)

**Ready for owner review within F02.** An independent safety reviewer
checked `0106bddb835a85cba59c61dd3d0128e9a4a5ce05` and the correction
at `69c282bf6b3b42d6f15b06c10918978c53cd556d`.

[Runner](../../../tests/f02/run.sh) lines 9–70 and 90–95 preserve
local execution, input pins, private cleanup and strict arithmetic.
The reviewer checked the instrumentation, runtime linkage and report
checks against the [replay](../../../tests/f02/README.md). Both direct
and Rust-linked paths passed in ordinary and sanitized author runs.

**AUD-F02-SAN-01 · Low · addressed on re-review.** An unrelated failed
equality could satisfy the old wrong-gain control. Lines 104–131 now
require the expected location and exact 0.125 versus 0.25 impulse
traces as well as exit 101 and clean sanitizer output. Both modes
deliberately provoke a different exit 101 at the count check and
require the gain matcher to reject it.

The reviewer checked the runner digest, Bash syntax and whitespace
without executing native code or accessing private logs. Address, leak
and undefined-behavior checks cover the tested C++ paths. Rust and
system libraries remain uninstrumented. F05, thread transfer and
real-time behavior remain separate questions.

Owner adjudication pending. No new release or licensing decision.
