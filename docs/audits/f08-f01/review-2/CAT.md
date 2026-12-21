# Catenae specialist re-review · CAT · 2026-12-21 UTC

I checked clean local heads with Git and compared each against RFC `b0bd5fff` and its previous PR head. Both revision diffs passed `git diff --check`.

## #5 F08 · `4d60d3ce306129eddfc64506f9b39821007d4d93`

**F08-CAT-01 · High · R7, V17 · Ready for owner review.** The path isolation criterion is met.

**Inspected.** Since `8d1416b6`, `tools/proof.py` lines 192–212 and 230–260 stage seven tracked inputs in private storage and require the independent `tools/html-assets.txt` inventory before recording outputs. The rehearsal checks the bundle against that record at `tools/rehearse.py` lines 12–26.

**Observed.** In a disposable clean clone I planted synthetic `local-only.so` and `local-only.txt` under both locally excluded source paths and ignored `src/__pycache__`. With Python 3.12.14, Rust 1.88.0 and mdBook 0.4.52, `build_book()` plus a placeholder plot passed `verify_assets()` with 42 paths and zero marker bytes. A synthetic record passed rehearsal. Adding either file to HTML then failed both checks. This targeted probe excludes PDF generation, content authorization and builder authentication.

## #6 F01 · `5fd1a3963afd4585dc28c222227b7c04b476828e`

**F01-CAT-01 · Medium · R3, V08/V13, II.04 and II.18–19 · Ready for owner review.** The revised checks satisfy the criterion by inspection.

**Inspected.** Since `393fde47`, `tests/f01/native.cpp` lines 89–102 and 154–201 clear a bounded trace after priming. Default and both chunked runs must match seven signed, in-range tags bitwise. Calls [7] and [2,5] must yield [4,3] and [2,4,1] respectively and reject the opposite schedule. This preserves split invariance at Catenae `d98523026da5c09570cbcccb02450ed704ae1dd9`, `requirements/stage.sdoc` lines 157–161. Fixed blocks remain model-only in `docs/ARCHITECTURE.md` under Model and identity.

**Observed.** Caller and runner SHA-256 digests matched the README. `bash -n tests/f01/run.sh` passed. Native execution relies on separate replay. F02 ownership, hosted use and redistribution remain pending.
