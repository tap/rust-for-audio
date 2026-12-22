# ORC finalization follow-up review

2026-12-22 UTC · base [e673512](https://github.com/tap/rust-for-audio/commit/e67351229a16aec6300e2d6945cfe8bcc6682c83)

**Ready for owner review of the fixed refusal experiment.** Independent
compiler and systems review of `c12a0e69bef9e450a9a1c319384a9a17d5a8aa1e`,
`e78010a68f27194854e1fe4e6fc90a085a50d7a4` and
[the report](../../../tests/f03/finalization/README.md) at
`05e7fd6d01fb940f45f03b4ad1904faf411cb561`.

**AUD-TGT-FINAL-01 · Medium · addressed.** R5, IV.26–27, V14.
Using the default tracker for the object could leave the expected
tracker empty. The JITDylib would match, removal could succeed and
failed materialization could already have removed the symbol.
[The plugin](../../../tests/f03/finalization/deny.cpp) lines 34–57 and
190–206 now checks the live resource key at load and removal. The
[runner](../../../tests/f03/finalization/run.sh) lines 72–81 registers
the first object on the default tracker in a second build. That run
must fail with the precise tracker diagnostic.

The reviewer checked LLVM 19.1.7 `Orc/Core.h` lines 571–572 and 1878
on key delegation, shell syntax, source pins, in-flight buffer
lifetime, error paths and readiness checks. Independent reconstruction
from the pinned emitter, validator and expected object hashes matched
the driver and validator digests and the entire 1,028-byte transcript.
The signed displacement predictions were +4,088, +4,084, −8,200 and
−8,204.

Native replay, binary hash and the two snapshots per buffer are author
evidence. An interrupted development run was discarded and the final
replay used unchanged inputs. No generated call. Earlier resolution
and the observed writable data mappings cannot establish executable
page protections, absence of aliases or a callable ABI.
[AUD-TGT-02 and AUD-TGT-03](../target/REVIEW.md#admission-blockers)
remain open.

Owner adjudication pending. No new release or licensing decision.
