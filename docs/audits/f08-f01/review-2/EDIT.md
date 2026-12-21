# Technical editor re-review · EDIT · 2026-12-21 UTC

I verified clean heads with `git rev-parse HEAD` and `git status --short`. I compared both trees with RFC `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and reviewed changes from the previous heads using `git diff`.

## PR #5 · F08 · ready for owner review
`4d60d3ce306129eddfc64506f9b39821007d4d93` after `8d1416b6`

**F08-EDIT-01 · Medium · criterion met.** In a disposable archive, Python 3.12.14 and mdBook 0.4.52 passed the original source, HTML and PDF comparisons with supplied plot data. Changing only the printed test selector to `-p missing` independently failed all three checks under G1. By inspection, the same reviewed commands drive replay and comparison for G1–G3 (`tools/proof.py` lines 42–49, 67–71, 143–151, 169–189, 215–224).

**F08-EDIT-02 · Medium · criterion met.** With compilation stubbed and identical successful output supplied, the original repair passed and `samples.clone()` failed the G3 shared-borrow check. Inspection confirms compilation and output assertions remain. For this pair the normalized files differ by one ampersand (`tools/proof.py` lines 130–140, `tools/test_proof.py` lines 109–115).

## PR #6 · F01 · ready for owner review
`5fd1a3963afd4585dc28c222227b7c04b476828e` after `393fde47`

Observed both fixture digests match the run record via `sha256sum`. Findings below rely on inspection of `tests/f01/`.

**F01-EDIT-01 · Medium · criterion met.** The seven signed tags peak at 7/8 on both ports. Splitting each call at four yields [4,3] or [2,4,1] in a separate log. Both outputs must match input bits (`README.md` lines 37, 50, `native.cpp` lines 154–200).

**F01-EDIT-02 · Low · criterion met.** Exact dry comparison rejects a one-step reduction at frame 21. The test restores that tag before independently challenging wet alignment with a one-frame shift and 2 × 10⁻⁷ tolerance (`README.md` lines 45, 55, `native.cpp` lines 242–278).

No compiler runs, full suite, learner trial or release replay in this review.

### PR #5 follow-up · 2026-12-21 UTC
`8723792325c5b69509c0a2260a3e0279e3c29c73` remains ready for owner review.

**F08-EDIT-02 remains met by inspection.** G2’s digest matches the vector excerpt. G3 permits one insertion at byte 66, excluding clones and extra borrows (`tools/proof.py` lines 108–112, 141–149). The second-borrow control at `tools/test_proof.py` lines 177–183 was inspected only. No builds.
