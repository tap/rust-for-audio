# Volume III · Fold

**Start at [III.01](src/01.md).** Use this directory and its five
[desk](desk/index.html) assets as a fresh, working snapshot. Work through
the numbered files in order. The 30 IDs match the [curriculum](../../docs/CURRICULUM.md).
Keep the [worked answers](answers.md) closed until your attempt.

Fold operates offline and resets state for every measurement. You can
select a stage and port, append a stage, pair or reorder lanes, undo a
structural change, copy a session, plot impulse and tone responses,
and generate PCM16 or Rust in a browser. For the separate Tauri host,
read [the desktop lab](../desktop/README.md). All device and native
compilation paths remain closed. Keep the earlier F07 vocabulary separate.
Fold's integer gains count eighths of unity.

## Open and test

On x86-64 Linux use Bash and Node.js 24.22.3. No npm install for the
model, plots, UI or 30 checks. For III.28 install rustup's 1.88.0
toolchain, a C linker and temporary storage permitting executables.
Run every command from the repository root after setup.

~~~bash
node book/volume-3/lab.cjs '(gain(4)|delay(2))'
node book/volume-3/check.cjs
~~~

The first command must print `[0,0,0.25,-0.125]`. The second
runs all [30 cases](check.cjs). Append the two-digit lesson number
to isolate one. Each check names its function and prints its ID on
success. Assertions stop the run on a discrepancy. Keep this suite
separate from the learner edits and the desktop policy test.

Open `book/volume-3/desk/index.html` in a browser that permits local
scripts. In managed browsers use an approved local static preview of
just the five assets if necessary. No third-party scripts or server
APIs are needed. The optional [browser rehearsal](browser.cjs) requires
Playwright 1.62.1 resolvable by Node, Chromium 156.0.8078.79 at
`/usr/bin/chromium` and permission to launch it. Requests are intercepted
in memory. This command needs no running web server.

~~~bash
node book/volume-3/browser.cjs
~~~

Reload for a fresh initial session. Importing grouped text or loading
a session clears history. Save copies of your score and session outside
the project before replacing them. Raw command-line text and pasted
data are untrusted. Never compile imported programs. Only the fixed
III.28 fixtures are compiled by the tests.

## Source map

| Anchor | Source | Check IDs |
|---|---|---|
| startup, commands | [Page controller](desk/editor.js) | 01–03, 07, browser |
| display, request | [Analysis and policy](desk/analysis.js) | 02–07, 25 |
| session, transactions | [Model](desk/model.js) | 08–12, 16, 19, 21–22, 30 |
| hierarchy, plots | [Page controller](desk/editor.js) | browser |
| grammar, contracts | [Model](desk/model.js) | 09, 13–17, 21–23, 26 |
| runner, exporters | [Model](desk/model.js) | 14–15, 18, 23, 25, 27–30 |
| generation | [Boundary and pulls](desk/analysis.js) | 20, 24 |
| command, witness | [CLI](lab.cjs), [Rust caller](witness.rs) | 01, 28 |
| checks, walkthrough | [Headless](check.cjs), [Chromium](browser.cjs) | 01–30, browser |

## Evidence and limits

2026-12-23 UTC · code `5f61ec79950bdb4b5fe585ceafdbee0e72714b4a`.
The commands above passed on Debian x86-64. On this host Node and
the browser needed permission for child processes. Rust 1.88.0
edition 2024 with warnings denied produced the predicted generated
trace in both debug and optimized builds. The browser test exercised
keyboard rejection, pointer repair, direct pointer drag, undo, a nested
selection removed by undo, a numeric readout, mobile horizontal fit,
session round trip, invalid text, a 192,044-byte download and matched
and denied host *doubles*. An earlier review found that undo always
focused the root when the selected leaf disappeared. The revised
test requires the surviving lane instead. See the separate desktop
record for Rust host coverage.

The current browser check additionally requires keyboard repair,
undo and swap. It compares the complete session after a keyboard
swap with one after dragging from the same initial state.

The browser renders the current view synchronously. Live installation,
overlap, recording, throughput, callback safety, real renderer stalls
under audio load, assistive technology and learner pacing remain
unverified. Check the [F07 record](../../tests/f07/README.md) for
separate synthetic stall evidence. No claim of Catenae export or
installed release support. See [Node](https://github.com/nodejs/node/blob/v24.22.3/LICENSE),
[Rust](https://github.com/rust-lang/rust/blob/1.88.0/COPYRIGHT),
[Playwright](https://github.com/microsoft/playwright/blob/v1.62.1/LICENSE)
and [Chromium](https://chromium.googlesource.com/chromium/src/+/main/LICENSE)
for terms and component notices. No third-party tools are bundled.

## Local control rehearsal

Use a separate fresh snapshot with a Rust-qualified engineer new to
web development. Keep identifying information and all completed records
out of Git. Record platform, tool versions, host variant, setup help,
first prediction, edit, result, unclear terms and any hints separately.
Preserve each first outcome and retest after revising a failed bridge.

| Checkpoint | Anonymous evidence to collect |
|---|---|
| III.01 | Launch the shell. Locate the host label, tree, probe and first impulse. Distinguish a desktop schema response from browser behavior. |
| III.02 | Before editing, predict model entry and revision for each request. Trace typing through serialization, authority check, local mutation and display. |
| III.03 | Change the second control independently. Explain the source level, resulting peak and difference from a scheduled ramp. |

Classify each outcome as independent pass, assisted, blocked or
incorrect. Human review is pending. Only the schema check reaches
Rust. The separate M5 host trial still requires an authorized
frequency command, validation and rejection in the actual host,
handling the error and changing a second control unaided. The local
rehearsal cannot supply that evidence. The owner decides pacing after
independent success and review. See [pedagogy](../../docs/PEDAGOGY.md).
