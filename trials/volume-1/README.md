# Volume I · Human reading trial

**Prepared for private use.** The book under test is the
[merge of #52](https://github.com/tap/rust-for-audio/commit/cf40c1d4e953cd30a334ce5771eb33f8dc4e7cab).
Use this revision for every reader in this round. The earlier
[short pilot](../../pilot/FACILITATOR.md) used replacement snapshots.
Here an experienced C++ DSP reader new to Rust works from an empty
directory through both capstone tasks in one project.

## Prepare two separate packets

1. In a clean checkout of `cf40c1d4e953cd30a334ce5771eb33f8dc4e7cab`,
   follow the [reader build](../../tools/READER.md). Check for I.01–26,
   35 pages and the cover revision `cf40c1d`. Use the same revision
   for all source files. Keep the forms from this directory.
2. Put [START-HERE.md](START-HERE.md), a blank [Record.md](Record.md)
   and the two reader outputs named `Volume-I.pdf` and `Volume-I.html`
   at the root of the reader packet. Optional print copies of the
   instructions and form may sit beside them.
3. Create `lessons/` there. Preserve the following paths under it.

| Paths from the book revision | Purpose |
|---|---|
| `rust-toolchain.toml`, `docs/PILOT_SETUP.md`, `tools/pilot-preflight.sh`, `pilot/README.md` | Toolchain, setup and required root marker. Stop after the preflight. |
| `pilot/guide/writer.rs`, `pilot/guide/move.cpp` | I.07 and I.09 helpers |
| `foundations/` excluding `answers/` and `REPLAY.md` | Lesson modules, starter and repair sources, printed checks, library and score |

4. Give the reader only this packet. Leave the practice directory absent.
   Keep the [facilitator guide](FACILITATOR.md), [blank scores](Scores.csv)
   and the full `foundations/` tree including answers together **separately**.
   No repository checkout or prebuilt output WAV is needed by the reader.

Book links still resolve to the public revision. Some checks contain
expected outputs. Separation relies on instructions and observation.
The reader packet supports the printed checker commands. The no-argument
`python3 foundations/verify.py` is an instructor replay that needs the
complete sources. Never collect participant data in this repository.

## Before the first session

Extract each archive into a new location. Check the revision and the 27
IDs against the reader headings, the lettered tasks and both records.
Run the setup check, create the project using the durable directory in
the instructions, close Bash, resume and verify the generated greeting.
Check that both helper files are present and that there are no answers,
pilot solutions, completed records or rendered WAVs in the reader copy.
Use a fresh extraction for the participant.

See [evaluation and retest policy](../../docs/PEDAGOGY.md#pilot-evaluation).
Keep setup observations, task evidence and automated checks distinct.
Human results, pacing decisions, tagged release checks and licensing
remain open.
