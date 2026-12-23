# Independent trial packet review

Initial inspection at trial commit `1c7a8beac7121cd46c9bf73da93e0232f2845d5a`, book `9260f699388d45d1e11ebb7f939d379a2d1b93a5`. Reviewed the extracted snapshot against the draft pedagogy, especially independent predictions, exercise evidence and reader setup. Initial Reader Book.html SHA-256 `e6467ff6975b459700c1801d8c3868eca800a8756bf455df28cf63d5cf6693f5`. Forms were being re-rendered during review. Findings below use the text, with no visual-layout conclusion.

## Findings on the initial snapshot

1. Reader Book.html → I.04 → Replay notes exposed the instructor outcome table in foundations/REPLAY.md. The assigned II.01 setup link exposed all six first faults, alternatives and results in book/volume-2/README.md. The IV setup README exposed later edit outcomes. The packet builder re-added linked files after exclusions. The reading copy still requested worked comparisons mid-trial.
2. Scores required a first failure on II.11 and evidence of loss before repair on II.20. The printed repair directions allowed editing first. Require an unchanged run before each repair.
3. IV.01 scoring demanded rejection by the original oracle. Changing only the CLI gain leaves first.py's fixed input file unchanged. Grade the requested prediction and observation.
4. START-HERE's instruction to read generated-code experiments as evidence could conflict with III.28's required trusted Rust fixtures. Distinguish the classroom check from native experiments.

## Checks and limits

- Linux x86-64, UnZip 6.00, Git 2.56.1, Python 3.12.14, Beautiful Soup 4.14.3 and Poppler 25.03.0. Extracted Reader, Facilitator and nested Finish separately. Ran `sha256sum --quiet -c SHA256SUMS` in each. Independently compared manifest membership and hashes, then every supplied source byte against `git archive --format=zip 9260f69`. All 253 Reader and 41 Finish source files matched. All 121 Reader HTML source articles matched their files. Internal HTML anchors resolved.
- CSV comparison found 114 distinct lesson/task pairs in matching order, covering 110 lesson IDs plus the second I.26 task, Bridge, Tour and Review. `pdftotext -raw` recovered every reader prompt and facilitator criterion after whitespace normalization. Compared selected grading claims against lessons and checks.
- Node v24.22.3 from Reader/source. `node book/volume-3/check.cjs NN` passed for 01–27 and 29–30 individually. Case 01 initially hit sandbox EPERM on child creation and passed after an approved retry. `node book/volume-3/lab.cjs '(gain(4)|delay(2))'` returned [0,0,0.25,-0.125]. From book/volume-4, `python3 -I first.py` matched with two silent tail frames. `bash -n verify.sh` and `bash -n run.sh` passed.
- No human, pacing, browser, desktop, hardware, generated Rust, native, installation, full build or end-to-end replay claim. Checks embedded in assigned source can expose expected values. Preserving first predictions still depends on the protocol.

## Independent retest at 51eb93aae35beed6cc249de1838e39011a9a6ed3

Reader.zip SHA-256 `d3795bca476537b66e400b94024727ec1bbdb18327a567f689b89f5832a9e6dc`. Facilitator.zip SHA-256 `188c33edc72c74ed66f47dbf2a2e5aabad1521e44c4735214c7b1269e72847a7`.

Repeated extraction, checksum, complete manifest, book pin, HTML link, CSV and form PDF checks. Verified all 149 Reader and 41 Finish source files against the pinned archive. Every retained source matched the initial extraction. All 117 embedded sources agreed. All 178 printed Bash blocks passed `bash -n` with Bash 5.2.37, and all quoted `$PACKET/` inputs resolved. The 114 paired records and all extracted prompts and criteria passed again. Reran the same Fold driver, III.02 and III.30 checks and IV.01 Python reference from the revised extraction with the same outcomes.

Findings 1–4 closed on retest. Reader omitted the replay and three volume README files from the filesystem and HTML articles. Nine answer references now defer comparison. The only Reader file under answers is the original-storage test used at I.10. START-HERE explicitly calls for first-run failure evidence for each Relay repair, distinguishes native reports from III.28 and limits compilation to the trusted fixtures. IV.01 no longer grades an unrequested oracle rejection.

Residual navigation issue. III.01 says to consult the snapshot guide if blocked, while the assigned snapshot link now directs readers to START-HERE. That guide directs a setup stop instead of reproducing the removed README's browser fallback. The unassigned Volume II instructor-only verify.sh also expects deliberately withheld solution files. Neither is a required command in the reading protocol. The review limits above still apply.

## Final disposition at f00391e1181ff9944c9c0d07bb34d744dee4b08d

| Archive | SHA-256 |
|---|---|
| Reader.zip | `b4675e2d486aff222e925ab8d137c0a3a85470527505b37c8ea12544376f4736` |
| Facilitator.zip | `34685056e753e767ac094fa1380ae8e2110056ec65cb36f30a09ac4b6c96f09b` |
| Nested Finish.zip | `9872fdd708ca8aadab25cfd54322e136d8fefc9ca12ecbbb4ea1c005922d2ed6` |

Both residual issues closed. The packaged START-HERE.md matches the trial commit. Both it and its PDF say this guide replaces the snapshot guide and direct readers to record blocked scripts and pause for setup help. Both explain that Record.csv covers tasks and that setup and debrief notes remain necessary. Reader omits only the unused II verifier relative to the prior file list. No Book.html reference requires it.

Repeated CRC, unique path, manifest membership and digest checks on all three archives in memory with Python zipfile and hashlib. All 148 Reader and 41 Finish source files matched the pinned book. All retained files were byte-identical to the prior retest except the two START-HERE files and the nested archive container, whose extracted contents matched exactly. Rechecked the 114 paired CSV rows and recovered all prompts and criteria from the PDFs. No outstanding findings within this review scope. The preceding limits still apply.
