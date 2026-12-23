# Four-volume private reading trial

Book [9260f69](https://github.com/tap/rust-for-audio/commit/9260f699388d45d1e11ebb7f939d379a2d1b93a5)
is the merged draft from PR #54. This trial covers all 110 lessons in
order, with 114 recording slots. The second I.26 task, the bridge and
the two closing tasks account for the difference. IV.32 remains optional.
The trials against earlier snapshots, including the short pilot on Mac
and Windows via WSL, remain separate.

## Use

Keep packets private and subject to the [distribution hold](../../tools/READER.md#distribution).
Use only trusted, independently reviewed sources. Check each extracted
folder with `sha256sum --check SHA256SUMS` in its own root before use.
Check the expected revision independently. The manifest checks integrity
within a packet. It cannot authenticate its origin.

- Give the reader **Reader.zip**. Start at [START-HERE](START-HERE.md).
  Record.md, Record.csv and printable Record.pdf are alternative formats.
  Retain setup, breaks and debrief notes even if entering results in CSV.
- Keep **Facilitator.zip** separate. Its guide includes scoring anchors.
  [FACILITATOR.md](FACILITATOR.md) and [criteria.tsv](criteria.tsv)
  contain the source material. Keep all responses outside the repository.
- Unlock **Finish.zip** only after recording IV.34. It contains the
  minimal offline projects and two worked inputs for the tour. Use its
  fresh source folder. Wait for the closing record before showing either
  Debrief file.

The reader copy omits the worked answer appendix and instructor replay
notes. It defers answer comparisons and directs setup questions to the
trial sheet. It retains expected observations in lessons and executable
checks. Collect the first prediction before exposing the expected result.
The file `foundations/answers/check_borrow.rs` is a required test fixture
for the printed I.10 learner command. It contains no solution function.
Read supplementary experiment reports as evidence only. The optional
desktop, private third-party inputs and live device experiments are outside
the packet. Some external references need internet access. Only the
assigned core lab commands are in scope for offline execution.

## Reproduce

Use the [collection build environment](../../book/README.md) on x86-64
Linux GNU. Require the merged book commit in local Git history. Build the
reference in its own clean worktree. Run these commands from the trial
checkout root with the prepared Python environment active. Use a fresh
worktree name and move any prior trial output aside first.

```bash
pin=9260f699388d45d1e11ebb7f939d379a2d1b93a5
git worktree add --detach ../reference-book "$pin"
(cd ../reference-book && python tools/edition.py --offline)
PYTHONPATH=tools python trials/four-volumes/packets.py ../reference-book/target/edition
```

The builder writes **target/four-volume-trial**. It uses Git objects from
the book commit for the lessons and source, checks the printed diagnostics
and text, matches all 49 figures, verifies embedded files and generates
the record and scoring tables from the same ordered task list.
Read the local results alongside the independent review. No automatic
upload, human scores, pacing acceptance or release action is part of this
build.
