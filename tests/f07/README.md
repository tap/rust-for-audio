# F07 · Nested structural editor experiment

**Partial evidence for R4, V07 and V15.** The question here is whether an ordered tree can drive both keyboard and pointer editing, while bounded synthetic snapshots survive a stalled display and a rate change. Patchwork is an original JavaScript fixture. It runs without an engine, device, compiler, network or third-party runtime dependency in the page.

The optional [Tauri host](desktop/README.md) exercises a single version check in a separate Rust workspace. Editing and telemetry remain in JavaScript. The packaged caller policy, webview behavior, audio reliability and framework choice under ADR 0005 remain open.

## Replay

Bash from the repository root on Linux x64. Use Node.js 24.22.3 for the model. The optional browser check also needs Playwright 1.62.1 resolvable by Node and Debian Chromium 156.0.8078.79 at `/usr/bin/chromium`. The standalone browser checks use preinstalled tools and require no Cargo setup. Tool provenance and redistribution review under V17 remain open. See the [Node test runner](https://nodejs.org/docs/latest-v24.x/api/test.html) and [Playwright routing](https://playwright.dev/docs/api/class-route#route-fulfill).

```bash
node tests/f07/test.cjs
F07_SCREENSHOTS=/tmp node tests/f07/browser.cjs
```

The browser check intercepts localhost requests in memory and serves only the five listed assets. No server is started. Omit the environment variable to skip screenshot writes. A direct local file navigation was blocked by this browser's administrator policy, and the sandbox initially denied a Chromium socket. The headless browser check used the permitted external process with in-memory assets.

For manual use, open `tests/f07/index.html` in a browser permitting local scripts, or use an existing local static preview of this directory. Select Drive on L. Choose Width and apply. Expect the error to name Width Out and Tone In with the mismatch. Choose Gain and apply, then undo. Expect focus on Drive. Select Parallel and swap to reverse L/R. Stall the display, change the rate and resume. Expect an empty trace before resume and a 5.80 ms window afterwards. The trace is independent of edits.

## Accepted language and authority

The project subset uses fully grouped `(a|b)`, two ordered mono lanes `parallel<a,b>` and `oversample<N,a>` for accounting only. Gain, drive, tone and width take a single canonical decimal integer. See the four explicit domains in `model.js`. These invented stages preserve channel count and imply no native mapping. Try `(parallel<gain(-3),drive(4)>|width(85))`. Text imports assign fresh IDs and reset undo. Headless sessions add a schema/registry header and an ID per node. No positions, focus, arbitrary links, sharing or move commands enter the grammar. Swapping exchanges siblings atomically. Undo advances revision while restoring the old IDs.

| Simulated caller | Commands and resource | Condition |
| --- | --- | --- |
| Exact object grant supplied separately | edit, swap, undo, import, reload in one in-memory model | Matching revision, burst cap, valid payload |
| Missing or different object, stale revision | None | Denied before parsing |
| Any caller | No file, recording, device, job or compiler operations | Commands absent |

Same-page JavaScript can access model data. This object-identity check tests policy behavior only. Rejections preserve the accepted tree, undo history and revision. Malformed authorized requests consume a rate slot. Only a packaged host can establish actual caller identity and bound bytes before IPC decoding.

### Limits for the synthetic fixture

- The input is already a JS string. Cap at 1,024 printable ASCII bytes including optional trailing spaces, then parse at most 31 nodes at depth 8. Each node has at most two children and one parameter. Unknown versions fail immediately. Migration expansion and native queue/concurrency limits are zero because those operations are unsupported.
- Base block 128 frames. Nested integer factors multiply with safe-integer checks through 8×, or 1,024 local frames. Sum leaf work up to 4,096 channel-frames in steps of 128. Reserve a conceptual four bytes per channel-frame, at most 16,384 bytes. This accounts for a synthetic workload only. No buffers are prepared from it.
- IDs 1–999999, eight undo snapshots and twenty requests per rolling second with synchronous validation. The tests cover byte, depth, node, nested rate, work/scratch, ID and burst boundaries plus the next increment, overflow, unknown versions, oversized input and stale or denied commands.
- Every 50 ms of virtual time generate 256 binary32 samples at 48,000 Hz. Keep one pending pull and one replaceable latest snapshot. Budget two queued payloads / 2,048 sample bytes, excluding the displayed trace, transient construction and JS overhead. Reject replies older than 100 ms. Cancel on rebind or reopen. Expect zero old replies displayed and recovery within 100 ms.
- For the recorded replay use exploratory ceilings of 100 ms process CPU per simulated stall and 25 ms wall time for one synchronous edit during the stall. Compare manually. These are observations on a shared host, excluded from deterministic pass/fail assertions. No audio underrun counter is available.

## Recorded local replay

Standalone replay at `37a95ca` after review of `5bf6d053ed0281131d17e2fb4a1d0ce752ab2c5b`. The two replay commands above passed. Seven model tests passed, including both parenthesizations, reordered identical siblings, transactional failures and both stalls. The Chromium smoke test reached the nested branch by keyboard, detected both ports in the error, repaired, undid with focus restored, stalled, swapped by pointer, changed rate and resumed. At 390 px the example initially needed horizontal scrolling. Stacking serial children vertically fixed it and the browser test now checks for overflow. Screenshots `/tmp/f07-smoke.png` and `/tmp/f07-mobile.png` were local inspection aids.

| Virtual stall | Peak queued | Replaced snapshots | Process CPU | Edit wall time | Process peak RSS |
| --- | --- | --- | --- | --- | --- |
| 1,000 ms | 2 / 2,048 B | 18 | 7.015 ms | 0.266 ms | 34,384 KiB |
| 2,000 ms | 2 / 2,048 B | 38 | 9.020 ms | 4.664 ms | 35,664 KiB |

Both cases cancelled one pull on edit and one on restart. While the current pull was outstanding, both old replies were rejected. The displayed snapshot identified generation 2, root node 1, Out, epoch 2, 44,100 Hz and frame 2,205. Edit time includes rebinding, producing a snapshot and issuing the next pull. Recovery was at virtual time +55 ms after restart with data aged 5 ms. The timing of delivery was injected. CPU includes generation and checks in each case. RSS is cumulative across the test process. Neither measures peak allocations, IPC latency or a blocked webview. The UI stalls snapshot consumption only. The synthetic producer and consumer share one thread.

Additional Bash checks passed. On the standalone revision the second command yielded `c31a3deeaf229528141e26a3811101e7fdbc5b827be75a2278bff13eab601516`.

The later browser adapter at `e550610` yielded `d18d0ba5ac652bd75f794c684cd74701990011c739358dfec9d772bc8b3cd903`. The seven tests and Chromium replay passed again, including the exact-limit import and a version-check stub accepting, rejecting the version and denying a request.

```bash
for source in tests/f07/*.js tests/f07/*.cjs; do node --check "$source" || exit 1; done
sha256sum tests/f07/{model.js,probe.js,editor.js,index.html,style.css,test.cjs,browser.cjs} | sha256sum
```

Keep F07 open. Replay with a packaged Tauri host and caller matrix, measured memory and real renderer stalls. M5 still needs the reference engine, audio load, independent assistive technology and learner trials, file and recording doubles and the remaining V15 cases. The browser checks do not exercise the Rust host, listings, a native backend or release process. Playwright reports Apache-2.0. Node and Chromium include third-party components with separate notices. No tool binaries or sources are included here.

### Review follow-up

See the [independent review and rechecks](../../docs/audits/f07/REVIEW.md).

- **AUD-F07-UI-01** Chromium pasted only 1,024 characters of `"gain(0)".padEnd(1024) + "!"` with the original field limit. After removing the limit the same clipboard test preserved all 1,025 characters, rejected the import and verified the prior revision and undo.
- **AUD-F07-UI-02** Both stall tests now bind to the edited revision and issue another pull before reopening. The browser interaction checks both cancellations while stalled.
- **AUD-F07-UI-03** Queue accounting now sums actual sample buffer byte lengths. In a temporary copy of the fixture, replacing `Float32Array(256)` with `Float32Array(512)` reported 4,096 bytes for one pending and one latest snapshot. Both stall tests failed on sample length.
- **AUD-F07-UI-04** Both chain groupings check the entire tree against a precomputed exchange of the original child objects, including after session reload. In a separate temporary copy, assigning ID 999999 to the first child after a chain swap failed the identity test. The title now covers mono imports too.

## Dedicated worker and blocked Chromium renderer · F07 / III.24 / V15

Can the synthetic producer keep replacing a single snapshot while the page
event loop is blocked for one and two seconds? Replay on the same Linux,
Node, Chromium and Playwright versions as above, from the repository root.

```bash
node --check tests/f07/producer.js && node --check tests/f07/renderer.cjs
node tests/f07/test.cjs
node tests/f07/browser.cjs
node tests/f07/renderer.cjs
sha256sum tests/f07/{model.js,probe.js,producer.js,renderer.cjs} | sha256sum
```

The isolated page and three scripts are intercepted in memory. No server
or changes to desktop assets. The [dedicated worker](https://html.spec.whatwg.org/multipage/workers.html)
runs the existing model and probe, producing every 50 ms and on each pull.
Only a pull can trigger a sample message. The next pull acknowledges the
previous transfer. Charge the actual buffer length until acknowledgement,
including across cancellation. Count detached storage once and add the
probe's latest bytes. Expect a peak of two payloads and 2,048 sample bytes.
This excludes displayed data, temporary buffers, message overhead and heap
retention. No claim about total memory or peak allocations.

A 200 ms worker timer edits Drive during the busy loop. The page expects
generation 2 on the same root, port, epoch and rate. It rejects delayed
generation 1 even with age set to zero, then displays a current sample.
A second outstanding reply crosses a restart at 44,100 Hz. Require two
cancellations, empty output on stale replies and a successful update in
epoch 2. Mutations isolate generation, epoch, node, port, rate, oversized
storage and the 100/101 ms age boundary. The output is a DOM sample readout.
Binding changes follow a scripted trace, without engine confirmation.

### Shared Debian 13 x86-64 replay

Base `439f0a9`, scripts at `78dc323` before a comment clarification, combined digest
`ed5e7d004dfc7aefbb6b7e98e6c5abf213adcc94707ee6771236c803a4167053`.
Syntax, seven model cases, browser smoke and both new stalls passed.
Chromium required an approved process outside the socket-restricted sandbox.
An earlier synchronous request attempt returned no timer snapshot. Before
the startup handshake even a busy loop could resume without an edited
reply. The worker now signals that it has received the first pull before
the renderer blocks. The cause of the earlier delay remains uncertain.

| Blocked ms | Timer ticks / replacements | Edit / completion past due ms | Resume to display ms | Current / reopened age ms | Renderer CPU ms |
| --- | --- | --- | --- | --- | --- |
| 1,000.3 | 20 / 18 | 0.9 / 3.1 | 20.3 | 0.7 / 3.1 | 1,090 |
| 2,000.3 | 39 / 37 | 3.2 / 3.6 | 11.2 | 2.8 / 0.1 | 1,850 |

Through pull 2 both reported 2 payloads / 2,048 B. Later transfers were
missing from that peak. Both runs had two cancellations and zero stale
displays. Worker edit plus rebind stayed within the exploratory 25 ms
budget. Age and resume to DOM update stayed within 100 ms. CPU is the
difference in summed Chromium renderer process times from
[SystemInfo.getProcessInfo](https://chromedevtools.github.io/devtools-protocol/tot/SystemInfo/#method-getProcessInfo)
around the exercise, including worker startup and the deliberate busy loop.
It exceeded the virtual fixture's 100 ms ceiling in both cases. Process
turnover can skew this comparison. Producer-only cost remains unknown.
Keep F07 open. No audio load or underrun counter, paint timing, packaged
host, assistive technology, analysis windows, fades or real port switches
were exercised. The Rust, book, native and release checks are outside this
isolated browser experiment.

### Review corrections on top of `7c72897`

See the [independent renderer re-review](../../docs/audits/experiments/telemetry.md).

**AUD-F07-UI-08.** The worker measures each detached transfer, including
the cancelled one at restart. The page acknowledges pull 4 separately and
waits for one final summary before asserting the whole run's peaks. This
also counts replacements when sampling on demand after the stall.

**AUD-F07-UI-09.** Check the expected pull, generation, root, port, epoch
and rate on all four replies, including the two rejected replies. Challenge
the receiver with an otherwise current reply carrying an old pull ID and
a 256-sample view backed by 4,096 bytes. Use the worker and page
[time origins](https://www.w3.org/TR/hr-time-3/#time-origin) plus their
monotonic readings. Require finite ages, no negative tolerance and at most
100 ms for display. Test zero, both sides of the limit, negative and
nonfinite values. Even a discarded reply must have a valid timestamp.

The five replay commands above passed with combined digest
`8803b2898bf6871f933c3bd1288c71f96f84602c968ccef493a5e3124304bc3a`.
Same host and tools. Both whole runs peaked at 2 payloads / 2,048 bytes
with two cancellations and zero stale displays. CPU again exceeded the
virtual ceiling. The scope limits above remain.

| Blocked ms | Timer ticks / replacements | Edit / completion past due ms | Resume to display ms | Current / reopened age ms | Renderer CPU ms |
| --- | --- | --- | --- | --- | --- |
| 1,006.9 | 20 / 19 | 8.2 / 9.6 | 4.5 | 2.1 / 0.2 | 1,160 |
| 2,000.0 | 40 / 39 | 1.1 / 4.8 | 43.2 | 37.4 / 0.8 | 1,940 |

All four temporary mutants failed on the expected checks during the first
stall. Replay from the repository root with Playwright also resolvable by
Node from the temporary directory.

```bash
set -eu
temp=$(mktemp -d)
cp tests/f07/{model.js,probe.js} "$temp"
check_mutant() {
  cp tests/f07/{renderer.cjs,producer.js} "$temp"
  sed -i "$2" "$temp/$1"
  if node "$temp/renderer.cjs" >"$temp/log" 2>&1; then echo "unexpected pass"; exit 1; fi
  grep -F "$3" "$temp/log" || { cat "$temp/log"; exit 1; }
}
check_mutant producer.js '/const buffer = token/i\  if (pull === 3) token.samples = new Float32Array(new ArrayBuffer(4096), 0, 256);' '4096 !== 2048'
check_mutant renderer.cjs 's/pending === pull && //' 'Accepted wrong pull'
check_mutant renderer.cjs 's/frame.samples.buffer.byteLength === 1024 && //' 'Accepted oversized backing store'
check_mutant producer.js '/const buffer = token/i\  if (pull === 4) token.time += 100000;' 'Invalid age on pull 4'
```
