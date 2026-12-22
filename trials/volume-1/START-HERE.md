# Rust & Sound · Reader instructions

**Volume I · I.01–26 · book revision cf40c1d**

Can you build an offline synthesizer from an empty directory using the book?
We are testing the instructions. A place where you cannot proceed is valuable
evidence. You can pause or withdraw at any time.

## Before opening the book

1. Use a fresh copy of the reader packet. Extract it in a private writable
   directory. Use local storage in your Linux home directory if using WSL.
   Copy `Record.md` somewhere private outside the packet. Edit it as text
   or use the printable record. Keep personal details and local paths out.
2. Open Bash in the extracted **lessons** directory containing `foundations`
   and `rust-toolchain.toml`. This is the checkout root throughout the book.
   Open `docs/PILOT_SETUP.md` in that directory. Follow the platform,
   installation and preflight instructions only. **Stop at Setup passed.**
   Ignore the older pilot and its trial sheet. Record any setup help.
3. Open `Volume-I.pdf` or `Volume-I.html` from the packet. Check the
   cover revision. Begin at I.01. Use the supplied files in `foundations`
   for source links. Links in the book go online. For the trial, leave
   worked answers, review records and checker implementations closed.
   Use the repaired examples when the book directs you to compare a
   diagnostic repair. Run the checks exactly where requested, including
   the printed arguments. Skip the prompts to compare
   with worked answers until the facilitator opens the debrief.

The reference run used x86-64 Linux. On macOS or Windows via WSL, note
any differences. Record WSL as WSL. No sound card or listening is required.
Do not play the diagnostic probes. For the final piece only, start at low
monitor gain if you choose to listen.

## Keep your work between sessions

Use one persistent directory for the entire trial. In **I.01 only**, replace
the line `LAB="$(mktemp -d)"` with the following two lines. Run each
command separately. If the directory already exists, stop and check whether
you are resuming. Leave existing work intact.

```bash
LAB="$PWD/../practice"
mkdir "$LAB"
```

Continue at `cd "$LAB"` in I.01. Keep the extracted folder where it is.
Before any command that replaces a file, save your edits separately. At
each break note the next step in your record. Keep the whole project,
including the files in `out`. I.24 changes the project layout. Never
repeat its directory copy over an existing `dsp` directory.

To **resume** after creating the project, reopen Bash in **lessons**.
Restore the setup guide's Python selection if needed. Run these lines,
stopping at any error. Confirm that you see the existing manifest and
source before continuing from your last step. Once I.02 has generated
`Cargo.lock`, check that it is still there too.

```bash
PACKET="$(pwd)/foundations"
LAB="$PWD/../practice"
cd "$LAB/tone"
ls Cargo.toml src/main.rs
```

## How to work

- Try the printed tasks yourself. Use the printed explanations, supplied
  examples, compiler messages and assigned references. Disable AI
  completions and avoid outside hints. If help arrives, record the point
  and kind of help. Keep the original attempt.
- Before running each probe, write a prediction and your reason. Afterward
  record the change, observation and any repair. For a diagnostic, note
  the code or category and the marked use. Predicted failures are part
  of the lesson. If an explanation opens in a pager, press `q` to exit.
  Stop at unexpected failures and note the first unclear step.
- Record minutes of active work separately from setup and breaks.
  Pause at any lesson boundary. There is no speed target. Natural breaks
  follow I.04, I.08, I.12, I.16, I.20, I.23 and I.25.
- Finish both tasks in I.26. Keep both WAVs locally. Record the test and
  file-check results, then complete the debrief questions. Share only
  the anonymous record you agree to share with the facilitator. Keep
  source edits, paths, logs and recordings private.
