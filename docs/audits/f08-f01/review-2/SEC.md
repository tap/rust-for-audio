# SEC · Security and supply chain · 2026-12-21 UTC

I verified both clean HEADs and compared them with their previous PR heads against RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf`.

## PR #5 · F08 · `4d60d3ce306129eddfc64506f9b39821007d4d93`

**Ready for owner review.** F08-SEC-01 (high, R6–7, V16–17, G1–3) meets the exclusion criterion for this fixture.

**Inspected.** `tools/proof.py` lines 73–74, 192–212 and 230–264 stage seven tracked inputs in private storage, reject links and check the generated tree against `tools/html-assets.txt` before recording hashes. The fixed paths constrain inclusion. Trust in the contents of authorized paths still depends on review and a clean builder.

**Observed.** In scratch with Python 3.12.14 and mdBook 0.4.52, I ran `build_book()` with the compilation step `mdbook test` omitted, then `plot()` with fixture samples and `verify_assets()`. Ignored `src/__pycache__/local-only.{so,txt}` markers stayed out. All 42 expected assets passed. Adding either marker directly to HTML before recording failed. `python -B -m unittest discover -s tools -p test_gate.py -k test_rehearsal -v` passed, including post-record substitutions.

## PR #6 · F01 · `5fd1a3963afd4585dc28c222227b7c04b476828e`

**Ready for owner review.** F01-SEC-01 (medium, R3/R7, V13/V17, II.01–08) meets the caller isolation criterion under the trusted-tool assumption.

**Inspected.** `tests/f01/run.sh` lines 16–44 verify the archive, clear include overrides, copy only the caller and check resolved Catenae dependencies before linking. The README revision section records passing normal and duplicate-header runs.

**Observed.** Caller and script hashes and upstream HEAD matched. With synthetic headers and GCC 14.2.0 `-std=c++17 -MM -Ibuild/include`, the runner's dependency check rejected the sibling duplicate beside the original caller. The isolated copy selected all nine direct headers under the intended directory and passed.

I did not repeat complete builds, native fixtures or the full suite, inspect hosted settings or verify redistribution rights. Full replay evidence is separate.
