# PR #54 · Volume III re-review

**Ready for owner review on all nine draft criteria with the integrated reader.** Independent frontend, DSP and teaching review on 2026-12-23 UTC. Compared `83ef2255951e052bafd37e4daefae06a5578bb04` with `112df415be149bf5d4281599fbb4c550582b129b`. Verified the companion reader at `ed26fac74b347aaeb21984302845ea49953f94f3` with identical `book/volume-3` sources. The Fold commit alone still inserts the greeting too early and uses the old III.18 line range. Owner disposition pending.

## Reproduction

Debian x86-64, Bash, Node 24.22.3, rustc 1.88.0, Playwright 1.62.1, Chromium 156.0.8078.79, Python 3.12.14 and Pandoc 3.1.11.1. From the repository root with local dependencies and executable scratch storage, run the following. The last command uses the original audit's `keys.cjs`, with `AUDIT` pointing at its directory.

```bash
node book/volume-3/lab.cjs '(gain(4)|delay(2))'
node book/volume-3/check.cjs
node book/volume-3/browser.cjs
node "$AUDIT/keys.cjs"
```

All 30 checks and both Chromium traces passed. Browser requests were intercepted locally. I also replayed `snapshot.cjs` and `ui/state.cjs` on both revisions, varied caller-owned values, repeated the lessons in Chromium and tested individual faults in scratch copies with `node check.cjs NN` from the copied volume directory. The paths below are relative to `book/volume-3`. IDs use the original AUD-54 prefix.

## Criteria and evidence

- **III.18/23 · DSP-01, INT-01, CAT-01, UI-01, JIT-03, SEC-03 · high · met.** `desk/model.js:197–242`, `check.cjs:174–213`. Originally changing gain 4 to −4 then 20 moved output from ¼ to −¼ then 1¼. Spoofing channel count admitted short frames and produced NaN. Two repaired plans retained ¼. Changing nested gain, pole, IDs, children, probe destination and port after preparation preserved both histories and original Out tags. After priming stereo delay(1), widths 0, 1 and 3 failed before advancing. The next full frame returned [¼, ½] with zero replacements. Borrowing the tree again or removing the metadata freeze each failed 18.
- **III.01–03 · CPP-05, EDIT-03 · medium · met with reader integration.** `src/01.md` introduces Promise handling before the greeting. `src/02.md` explains message shape, authorization, parsing, destructuring and rejection before Tune. Counting calls in the five-row exercise gave entry no/yes/no/yes/yes and revisions 1/1/1/2/2. Chromium gave revisions 2/2/3 for 375/19/375 Hz. After reload Level 4 raised the peak from ⅛ to ¼ FS and 5 left it there. `README.md` reserves host validation for M5. At the companion pin I used `tools/edition.py` functions `Edition([3], rev).build()`, `offline` and `verify` with a scratch PDF. Both HTML and the 41-page PDF placed the greeting after the explanation and before “Extend the trace”. The delay excerpt covers lines 209–216.
- **III.24 · DSP-02, INT-02, UI-02, VER-03, SEC-01 · medium · met.** `desk/analysis.js:104–137`, `check.cjs:264–298`. Out → In → Out and relabeling an old reply both passed incorrectly on the prior pin. Both now fail, including same-label rebinds and generation changes. Altering returned ID or timestamp could neither release the occupied slot early nor revive expired work. Correct acknowledgement released it once. Fresh data passed at 100 ms and failed at 101 ms.
- **III.28 · RUST-06, JIT-04, SEC-03 · medium · met.** `desk/model.js:274–285`, `check.cjs:314–347`. Raw parser output formerly emitted two `sundefined` fields. Missing, duplicate, noninteger and out-of-range IDs now fail before emission. The fixed `(delay(1)|delay(2))` snapshot emitted s2 and s3 and produced [0,0,0,½] with warnings denied in both default and optimized builds.
- **III.12–15 · CAT-02 · medium · met.** `src/15.md`, `check.cjs:141–149`. Sending [½,0], [0,−¼] and two silent frames through the repaired pair yielded two silent frames then [¼,0], [0,−¼]. Sharing one delay by length, swapping outputs and allowing unequal delays each failed 15.
- **III.08/19 · UI-04, SEC-02 · medium · met.** `desk/model.js:123–191`, `check.cjs:84–98,214–238`. Loading ID 999999 then importing reports “node ID exhausted” without changing revision or history. A rejected load did not reset allocation. Loading ID 6 then importing yielded 7 in Node and Chromium. An incomplete pair at 999998 left the last ID available. Retaining the old maximum across loads failed 08. Recycling on undo failed 19.
- **III.16 · CPP-06 · low · met.** `src/16.md`, `check.cjs:150–162`. I recorded the displayed revision separately. Changing the right delay from 2 to 3 preserved both session bytes and revision. Cancel and reload preserved bytes and advanced revision once.
- **III.11 · UI-03 · low · met.** `browser.cjs:24–70`. Tab, Shift+Tab and Enter alone rejected Pair, repaired at Root and undid it. Focus followed node 2 → 1 → 1 at revisions 1 → 2 → 3. Keyboard Swap and sibling drag from fresh starts produced identical sessions with IDs 1.3.2 and score `(delay(2)|gain(4))`.
- **III.01 · EDIT-05 · low · met.** `src/01.md`, `lab.cjs:5–8`, `check.cjs:20–23`. A second argument was refused. Appending one zero inside the scratch driver's array with delay 3 yielded [0,0,0,¼,−⅛]. Dropping the negative tag only for delay 3 failed 01.

## Limits

R1/R2/R4 draft evidence only. The asynchronous double treats push as acquisition. It keeps the latest arrival, even when a timestamp of 5 follows 10. This does not demonstrate ordering of pre-acquired frames in a real transport. F07/M5 still require installed host, learner, assistive technology and live-load evidence. No device, live callback, packaged WebKit, third-party program compilation or release qualification was attempted.
