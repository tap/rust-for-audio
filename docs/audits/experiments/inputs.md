# Inputs follow-up review

2026-12-22 UTC · base [f5eb158](https://github.com/tap/rust-for-audio/commit/f5eb158a58bad62dceef9734aa97baa9efcdd30e)

**Ready for owner review on this trusted Linux host.** Independent
supply-chain and verification review at `adde5c31bec976c4deb3ce937b7c44cea8e2e704`
and [the report](../../../tests/f03/INPUTS.md) at
`5c9cfe43b41b28a164df7e21cfa14670c9e59e7e`.

- **AUD-TGT-IN-01 · Medium · addressed.** An anonymous mapping can
  ignore its descriptor. It could satisfy a required file slot, as
  could a writable and executable cache mapping. [The checker](../../../tests/f03/inputs.py)
  lines 52–54 and 74–95 now distinguish anonymous mappings and enforce
  per-file flags. Lines 120–125 exercise both substitutions.
- **AUD-TGT-IN-02 · Low · addressed.** A matching trace could hide
  extra output, including tracer diagnostics. Lines 133–140 and
  167–170 compare reconstructed writes with both captured files and
  inject one mismatch per stream.

The reviewer constructed a 119-record synthetic example covering all
16 library roles and the cache. It passed the checker and its 14
controls. Deleting, repeating or inserting an anonymous writable and
executable mapping at each row produced 357 rejected variants. The
reviewer checked pins, links, counts, package notices and shell syntax.

Native replay and interpreter inspection are author evidence. The
reviewer used no private trace. R5 and V14/V17 remain partial.
[AUD-TGT-01](../target/REVIEW.md#admission-blockers) still needs trusted
roots, build inputs, file identity and installed-package evidence.

Owner adjudication pending. No new release or licensing decision.
