# Frontend and systems re-review · UI

2026-12-21 UTC. I verified both clean heads with `git rev-parse HEAD` and `git status --short`. I inspected changes from RFC base `b0bd5fff55b6a4db9c4a751f248c625979270ccf` and the respective prior heads `8d1416b` and `393fde4`.

## PR #5 F08 · Ready for owner review within this lens

`4d60d3ce306129eddfc64506f9b39821007d4d93`

**F08-UI-01 · Medium · R2/R6, M1, V16, G1.** The text equivalent and both requested controls meet the original criterion.

**Observed.** In a disposable Git archive I ran `mdbook build book/volume-1 --dest-dir "$PWD/target/f08/html"`, supplied the nine expected samples and halves to `plot`, then called `check_html`, the PDF renderer and `check_pdf`. HTML and selectable PDF text identify frames 2 and 6, inputs +1 and −1 FS and outputs +0.5 and −0.5 FS. Both pages passed. Deleting the caption and independently hiding the image with `display:none` triggered their respective G1 failures.

**Inspected.** See `book/volume-1/src/gain.md:13–15`, `tools/proof.py:169–175,225–227` and `tools/test_proof.py:154–160`. As scoped in `tools/README.md:33`, dimensions cannot prove visibility. In a further trial `opacity:0` passed while `pdftoppm` showed a blank plot area. Retain visual review. The unchanged render showed both curves and caption.

## PR #6 F01 · Ready for owner review within this lens

`5fd1a3963afd4585dc28c222227b7c04b476828e`

**Inspected.** No previous UI finding or new regression. `tests/f01/native.cpp:119–201` checks flattened groupings and asymmetric routing, then records chunk lengths independently of unchanged samples. `docs/ARCHITECTURE.md:23–27` retains project grouping and separates chunking from fixed blocking. Native export remains disabled under `tests/f01/README.md:5`.

**Limits.** Python 3.12.14, mdBook 0.4.52, WeasyPrint 66.0 and Poppler 25.03.0. No compiler builds, full suite, hosted CI, browser or assistive technology tests. Editor behavior awaits F07/V15.
