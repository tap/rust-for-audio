# PR #54 · Independent reader and CI re-review

**Ready for owner review of the five draft criteria. Keep public distribution on hold.** 2026-12-23 UTC. Verification and supply-chain review of `ed26fac74b347aaeb21984302845ea49953f94f3` against `112df415be149bf5d4281599fbb4c550582b129b`, with follow-up checks at `55efdcbf8d1ad82e9e5ca74a2c1e78ffa5389104` and `a37ad75c8c607d996cdc34fab6709c6c1af9a220`. Both follow-ups changed only the assembler and its tests.

## Evidence

From the repository root on Debian x86-64, Bash, Python 3.12.14, Rust 1.88.0, Git 2.56.1, Pandoc 3.1.11.1, WeasyPrint 66.0 and Poppler 25.03.0. Used disposable files and in-memory substitutions. At the final pin these suites passed 11, 8 and 3 tests respectively.

```bash
python tools/edition_tests.py
python tools/reader_tests.py
python -m unittest discover -s tools -p test_gate.py -v
```

- **I.16 · RUST-01, VER-01 · high · met.** `book/edition/excerpts.tsv:15`, `tools/edition.py:86–102`. Ran `rustc +1.88.0 --edition=2024 --emit=metadata --error-format=json --out-dir "$D" FILE` on `foundations/twice.rs` and `foundations/envelope.rs` with a temporary output directory. E0382 identified the move at 23 and primary use at 24. The repair compiled. Both calls appear in the collected HTML and PDF at lines 17–25 of the source. All 15 error fixtures passed span checks. Changing I.16 to 2–9 or 24–25 failed even after recomputing the excerpt digest.
- **VER-05 · medium · met for the collection.** `tools/edition_inventory.tsv` and `tools/edition.py` functions `verify_inventory`, `check_layout` and `verify`. All 49 entries matched. Setting III.03 to lines 8–17, swapping in III.04, dropping IV.15 or renaming its test each failed. Real two-line PDF samples passed at four spaces and failed at zero or six. Adding `#[ignore]` before `fn iv_15_block` escaped the first inventory check. At `a37ad75` it failed, as did the supplied conditional-test control. The inventory checks names and source, so separate execution of the companion tests is still required.
- **VER-06 · medium · met locally.** `.github/workflows/{f08,reader}.yml`, `tools/gate.py` and `tools/edition_tests.py` coverage. Every PR selects the aggregate, and fork collection skips block success. Replacing only the curriculum returned to the coverage test rejected renumbered I.16 and IV.34. Appending IV.35 escaped the old 110-row slice and failed at `a37ad75`. Ran `python tools/gate.py` with `report`, `report-collection` and `verify` using HEAD as GITHUB_SHA and synthetic JOBS from the two reports. All three current jobs passed. Absent, skipped, cancelled, failed, old revision, old tree, wrong feature and wrong target collection results each failed. Both workflows retain read-only contents, pinned checkout and disabled credential persistence.
- **SEC-04 · medium · met.** `README.md` and `book/README.md` remove download guidance and warn at entry. Checked `tools/reader.py` and `book/edition/opening.md` in rendered HTML and extracted PDF text. The untrusted-preview warning and independent review direction precede lesson commands on the foundations cover and collection page 2. Moving the first command ahead of the warning failed my ordering check.
- **SEC-05 · high for distribution · private-build mitigation met.** `tools/READER.md` requires separate owner clearance. Neither workflow uploads the books. `pdffonts` showed six DejaVu subsets with embedding and Unicode mapping. `tools/pdf_assets.py` logged host font SHA-256 values and fontversion 155320. I matched the full `tools/dejavu-notice.txt` against the core, extra and mono package notices (2.37-8) and PDF text after whitespace normalization. Substituting a foreign name, losing embedding or removing the trademark marker failed. Family and style checks cannot establish binary provenance or rights.

## Render regression and limits

I reproduced a rejected offline build at `ed26fac`. Poppler placed list counters 1 through 5 across the IV.34 paragraph at page 127. At `55efdcb` the ordered page-end counters passed. Changing 5 to 6, removing “both distinguished” or altering the I.16 call in extracted text still failed. I checked the coordinator's collection builds with `edition.verify`, `pdftotext -raw`, `pdffonts` and `sha256sum --check` on each manifest and built the foundations reader locally. At `a37ad75` the foundations reader had 36 pages. The standard and offline collections had 161 and 166 pages with 1,769 text checks each.

No hosted Actions, branch protection, device, native or deployment trial. Public release still needs independent V16–17 evidence including a trusted rebuild, package and notice review, separate chapter-site review and owner authorization.
