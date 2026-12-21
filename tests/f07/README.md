# F07 · Nested structural editor experiment

**Partial evidence for R4, V07 and V15.** The question here is whether an ordered tree can drive both keyboard and pointer editing, while bounded synthetic snapshots survive a stalled display and a rate change. Patchwork is an original JavaScript fixture. It runs without an engine, device, compiler, network or third-party runtime dependency in the page.

The Tauri hypothesis remains open. On this Linux host `pkg-config --modversion webkit2gtk-4.1` could not find WebKitGTK. No `cargo-tauri` command or cached Tauri crates were found. No package was built. There is no evidence here for effective permissions, caller authentication, IPC, webview navigation policy, audio reliability or a choice of frontend framework under ADR 0005.

## Replay

Bash from the repository root on Linux x64. Use Node.js 24.22.3 for the model. The optional browser check also needs Playwright 1.62.1 resolvable by Node and Debian Chromium 156.0.8078.79 at `/usr/bin/chromium`. These are preinstalled host tools, with no package install, Cargo change or new lockfile. Tool provenance and redistribution review under V17 remain open. See the [Node test runner](https://nodejs.org/docs/latest-v24.x/api/test.html) and [Playwright routing](https://playwright.dev/docs/api/class-route#route-fulfill).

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

Base `a5e848755f33fce17c04c23a710ebb4fd911a86e`. The two replay commands above passed. Seven model tests passed, including both parenthesizations, reordered identical siblings, transactional failures and both stalls. The Chromium smoke test reached the nested branch by keyboard, detected both ports in the error, repaired, undid with focus restored, stalled, changed rate, resumed and swapped by pointer. At 390 px the example initially needed horizontal scrolling. Stacking serial children vertically fixed it and the browser test now checks for overflow. Screenshots `/tmp/f07-smoke.png` and `/tmp/f07-mobile.png` were local inspection aids.

| Virtual stall | Peak queued | Replaced snapshots | Process CPU | Edit wall time | Process peak RSS |
| --- | --- | --- | --- | --- | --- |
| 1,000 ms | 2 / 2,048 B | 18 | 12.025 ms | 0.180 ms | 34,256 KiB |
| 2,000 ms | 2 / 2,048 B | 38 | 6.409 ms | 0.114 ms | 35,664 KiB |

Both cases cancelled one pull, refused its late reply while a new one was outstanding and displayed a 44,100 Hz snapshot captured at frame 2,205. Recovery was at virtual time +55 ms after restart with data aged 5 ms. The timing of delivery was injected. CPU includes generation and checks in each case. RSS is cumulative across the test process. Neither measures peak allocations, IPC latency or a blocked webview. The UI stalls snapshot consumption only. The synthetic producer and consumer share one thread.

Additional Bash checks passed. The second command yielded `c697e6326248779b0dca1add022f1ccc1f0121b67f6f644d39743ea74c8f9b27`.

```bash
for source in tests/f07/*.js tests/f07/*.cjs; do node --check "$source" || exit 1; done
sha256sum tests/f07/{model.js,probe.js,editor.js,index.html,style.css,test.cjs,browser.cjs} | sha256sum
```

Keep F07 open. Replay with a pinned Tauri host and packaged caller matrix, measured memory and real renderer stalls. M5 still needs the reference engine, audio load, independent assistive technology and learner trials, file and recording doubles and the remaining V15 cases. No Rust, listing, native, release or hosted CI checks apply to this isolated JS experiment. Playwright reports Apache-2.0. Node and Chromium include third-party components with separate notices. No tool binaries or sources are included here.
