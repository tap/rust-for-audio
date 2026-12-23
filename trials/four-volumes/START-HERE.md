# Follow one sound through four volumes

**Private reading trial · Book 9260f69 · 110 lessons**

Can you build a synthesizer, trace an audio engine, edit a signal path and
explain what runs after a failed edit? We are testing the book. If a step
leaves you guessing, that is useful evidence. Work at your pace. Pause,
skip a question or withdraw at any time.

## Before opening Book.pdf or Book.html

1. Use a fresh **Reader** folder extracted to private, writable storage.
   Open only files your facilitator has verified. Keep a copy of **Record.md**
   outside the folder, or print **Record.pdf**. Record.csv is an alternative
   for tasks. Keep the setup and debrief notes too. Use a random attempt code.
   Do not include names, paths, recordings, device IDs or logs.
2. Use Bash on x86-64 Linux GNU. At the start of each volume, the checkout
   root means **Reader/source**. For Windows via WSL, work under the Linux
   home directory. Record WSL separately. On macOS arrange a Linux environment
   for the full route. Record any exploratory Mac work separately.
3. From **source**, follow **docs/PILOT_SETUP.md** through the words
   **Setup passed**. Ignore the older pilot directions after that point.
   You need Python 3.12, Rust 1.88.0 with Clippy and rustfmt, GNU g++ with
   C++17, binutils, Node.js 24.22.3 and a browser permitting local scripts.
   Install tools before working offline. Check the following from **source**.

```bash
rustc +1.88.0 -vV
node --version
command -v ar nm readelf ld
```

Confirm host `x86_64-unknown-linux-gnu`, Node `v24.22.3` and all four
tool paths. Stop on setup trouble and record any assistance separately.

## Make your first attempt count

Open the book at I.01. Before revealing a result, record a prediction and
reason. Then log the command or edit, actual observation, any error and
your repair. For a Rust error include the code and marked use. Include
every printed task, even when one record covers several probes. Note
the first confusing word or step and active minutes. Stop at unexpected
failures. Keep the original attempt if you try again.

Use the assigned references and compiler messages. Disable AI completions.
Leave unassigned checks, hints and worked answers closed until debrief.
HTML source links show fixed text. Edit the extracted files only where
directed. Back up edits before replacing files. Use only the offline
exercises. Read the hardware, desktop-host and native JIT reports as evidence. Leave devices stopped. Never play diagnostic probes.

## Keep your project across sessions

In I.01 start in **Reader/source**. Keep the printed `PACKET` line.
Replace only `LAB="$(mktemp -d)"` with these lines, one at a time.

```bash
LAB="$PWD/../practice"
mkdir "$LAB"
```

Stop if that folder already exists. Continue with `cd "$LAB"` and the
printed Cargo command. Keep the whole project, including the output files.
Record the next step before each break. To **resume** after project creation,
reopen Bash in **Reader/source**, restore your tool selection and run these
lines separately. Check that the manifest and source are present. After
I.02, also check that Cargo.lock remains present.

```bash
PACKET="$(pwd)/foundations"
LAB="$PWD/../practice"
cd "$LAB/tone"
ls Cargo.toml src/main.rs
```

- **I · Rust & Sound.** Use this same project through I.26. At I.24 never
  copy over an existing dsp directory. Keep both I.26 takes. Complete
  tasks Y and Z separately. Predict the four-frame bridge before uncovering
  its table.
- **II · Relay.** Reopen Bash in **Reader/source**. Follow II.01 into
  **book/volume-2**. Resume there. Keep one practice.rs for all six repairs.
  For each repair run the named check on your unchanged function first.
  Record its failure, edit it and rerun to check both builds. Read all
  three contract files before II.14.
- **III · Fold.** Return to **Reader/source**. Open
  **book/volume-3/desk/index.html** in the browser. Use the browser route.
  This sheet replaces the snapshot guide. If local scripts are blocked,
  record the restriction and pause for setup help. Skip the desktop build. Copy session text and the displayed
  revision separately before reload. Mark browser observations as local.
  Run the III.28 check on its two trusted Rust fixtures only. Never
  compile an imported program.
- **IV · The Audio Compiler.** Start and resume in
  **Reader/source/book/volume-4**. Restore each experimental change before
  continuing. Keep your IV.34 trace. Record which program ran.
- **Final lab.** Once IV.34 is recorded, obtain **Finish.zip** from the
  facilitator. Extract it separately. Open Bash in **Finish/source**.
  Continue at *One score, three ways to process it*. Use fresh output
  names. Keep control and edited takes separate. Listening to the finished
  music at low gain is optional.

Finish the closing review and debrief before looking at worked answers.
Share only the anonymous notes you agree to share. Keep code and WAVs local.
