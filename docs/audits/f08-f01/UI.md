# Frontend and systems architecture review · UI

2026-12-21 UTC. I verified the candidate heads with `git rev-parse HEAD` and inspected their diffs against RFC baseline `b0bd5fff55b6a4db9c4a751f248c625979270ccf`.

- **#5 F08 — revise** · `8d1416b64182c2b4ecb61b4ef440623185b62993`
- **#6 F01 — ready for owner review** within this lens · `393fde476d261b9666bfc52bf60f256cb1e9d413`

The finding is open and unassigned. Disposition, rationale, resolution PR or commit and independent re-review are pending.

## F08-UI-01 · Medium · The PDF loses the gain plot’s text equivalent

**Scope.** R2, R6, M1/F08, V16, G1 (unnumbered proof). See `docs/VERIFICATION.md:48`, `docs/PEDAGOGY.md:36`, `book/volume-1/src/gain.md:13` and `tools/proof.py:114–128,147–151`.

**Evidence.** I ran `mdbook build book/volume-1 --dest-dir "$PWD/target/f08/html"` in a disposable Git archive. I called `plot` with the nine expected inputs and their halves and used the candidate’s article extraction, PDF rendering and `check_pdf` steps. The HTML and PNG hashes matched the recorded values. HTML describes the signed extrema and their frame indices in the image alternative. The PDF passed and `pdfimages -list` found the plot. Yet `pdfinfo` reported an untagged document, `pdfinfo -struct` produced no structure and `pdftotext -layout` showed no equivalent description. A print-only rule hiding the image also passed with zero images. The check examines the alternative before export and only pages and listings afterward.

**Impact.** A reader using PDF text alone has to derive the plotted results from code. The only statement identifying the two peak frames disappears in this format. This affects an explicit F08 check even though broader accessibility testing is deferred.

**Proposed resolution and closure.** Include a selectable caption derived from the same description. In a local trial inserting it immediately after the image preserved two pages, all listing comparisons and the image, and made the description extractable. Verify both exports identify frames 2 and 6 with input +1 and −1 FS and output +0.5 and −0.5 FS. Require separate negative controls removing the PDF caption and hiding the plot to fail.

## F01 boundaries and later risks

I checked the candidate pin, fixture digests and relevant serial and parallel mappings against the authorized local headers. Both serial trees map to one native type, so reconstructing parent slots from that type would lose grouping. `docs/ARCHITECTURE.md:23–27` preserves the project tree and separates fixed blocking from chunking. The asymmetric channel test and split schedules in `tests/f01/native.cpp:118–150,168–174` support those distinctions. Export remains disabled under `tests/f01/README.md:5,96`. No current UI defect found.

**Limits.** Rendering used Python 3.12.14, mdBook 0.4.52, WeasyPrint 66.0 and Poppler 25.03.0. I did not run Rust or native builds, hosted CI, a browser or assistive technology. Session identity, invalid edit handling, Tauri authorization, keyboard navigation and renderer stalls remain future F07/V15 work.
