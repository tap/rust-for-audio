# Collected edition · integration review

2026-12-23 UTC · base `cf40c1d` · integrated manuscript `0afdfc2`.
The Volume II and IV authors exchanged review assignments. The integrator
reviewed III, and its author checked the desktop adapter. Separate reviewers
also challenged the full render. This record covers the offline teaching
path. Keep the [Volume I audit](volume1.md) and target reviews in force.

## Findings and rechecks

- **AUD-II17-RESET-01 · Low · V04/V08 · addressed.** At `668c764`,
  clearing only slot zero passed all 20 probes. The [reset test](../../../book/volume-2/engine/tests/listen.rs)
  at `3d22051` inserts a second nonzero sample and covers every supported
  length. Independent replay exposed a residual 0.25 at length two.
  The faulty edit failed in both profiles and the real reset passed.
  Review also covered the [unsafe boundary](../../../book/volume-2/checks/half.rs),
  the II.13 host link and denials and II.14 missing linkage and changed gain.
- **AUD-III-FOCUS-01 · Low · V15 · addressed.** Undo could delete a nested
  selection and move focus to the root at `ac7c12d`. The [editor](../../../book/volume-3/desk/editor.js)
  walks to the nearest surviving parent at `5f61ec7`. The integrated
  [Chromium replay](../../../book/volume-3/browser.cjs) checked nested undo,
  keyboard operation, drag and drop, download and narrow layout.
  Independent desktop staging also matched all five assets, the lock,
  permissions and old-token denial. The [recipe](../../../book/desktop/README.md)
  now returns readers to the lesson root after the build.
- **AUD-IV19-ASM-01 · Low · V11 · addressed.** At `9eaa95d`, a packed
  multiply outside the named block could pass IV.19. At `ade289b`
  the inspection is scoped to the named block. Independent scalar and
  packed instruction substitutions both failed as intended.
- **AUD-TOUR-REJECT-01 · Medium · addressed.** At `d084628` an unrelated
  exit 77 with empty output counted as rejection. The [tour](../../../tools/tour.py)
  at `46d39ca` requires the expected exit code, exact diagnostic and
  empty stdout for each of five bad scores in each implementation.
  Independent substitutions of exits 77 and 0, wrong diagnostics
  and stray stdout all failed.

## Reproduction and results

Follow [the reading guide](../../../book/README.md#check-the-projects)
from a clean checkout. Local runs used Debian 13 x86-64, GNU C++ 14.2,
Rust 1.88.0 with LLVM 20.1.5, Python 3.12.14 and Node 24.22.3.

- `python3 foundations/verify.py` replayed I.01–26.
  `bash book/volume-2/verify.sh` passed 20 probes in both profiles
  and six repairs. `node book/volume-3/check.cjs` passed 30 checks.
  `node book/volume-3/browser.cjs` passed with local Chromium.
  `bash book/volume-4/verify.sh` passed 34 lesson checks in both
  profiles and the kernel inspection.
- `python3 tools/tour.py` produced the expected four samples
  and 950,402 matching binary32 frames including the drain. The
  integer prediction matched the resulting PCM. Repeating with
  `python3 tools/tour.py '((gain(-3)|delay(1))|delay(2))'` gave
  950,403 matching frames. An independent integer check confirmed
  three leading zeros and rounding ties away from zero.
- `python tools/edition_tests.py`, `python tools/edition.py` and
  `python tools/chapters.py` passed using WeasyPrint 66, Pandoc
  3.1.11.1, Poppler 25.03 and mdBook 0.4.52. The combined PDF at
  `0afdfc2` had 154 pages and passed 1,685 text checks.
- The separate [desktop recipe](../../../book/desktop/README.md)
  passed formatting, check, Clippy, tests, link and mock IPC with
  Rust 1.94.1, Tauri 2.13.1, GTK 3.24.49 and WebKitGTK 2.52.6.
  Browser doubles and mock requests leave live WebKit behavior open.
- Private replays of `bash tests/f02/run.sh <authorized-checkout>`
  and `bash tests/f03/run.sh <llvm-19-prefix>` passed within
  [F01 limits](../../../tests/f01/README.md#rights-by-operation).
  F02 exercised the confined C++ bridge. F03 stopped at ORC definition
  of a separate template. No third-party checkout or build output is
  part of this edition.

No evidence here qualifies a hardware callback, embedded deployment,
generated Catenae execution or live replacement. Human comprehension,
other platforms, licensing and release approval remain separate.
