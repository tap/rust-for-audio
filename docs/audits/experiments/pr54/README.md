# PR #54 · Four-volume repair and independent re-review

23 December 2026 UTC · [Draft PR](https://github.com/tap/rust-for-audio/pull/54) · [Protocol](../../PROTOCOL.md)

**Ready for owner review of the offline draft. Keep distribution on hold.**
Nine independent reviewers and the coordinator recorded 47 observations
on `112df415be149bf5d4281599fbb4c550582b129b`. They recommended revision.
The 26 rows below retain the highest severity for each cause. Four high
priorities affected the teaching draft. The fifth covers distribution only.

Separate implementers worked on the lessons and the publication checks.
Four fresh reviewers tested the corrections against the original criteria.
The integrated candidate is `a37ad75c8c607d996cdc34fab6709c6c1af9a220`.
Each linked report gives the exact revisions and scope it examined.
The I–II and III sources match their reviewed tips. IV gained a correction
to the inspector and answer key, independently retested on `ed26fac`.
The publication review includes the final integration changes.

- [Volumes I and II](I-II.md) cover eight criteria, including the actual learner edit and the minimal consumer.
- [Volume III](III.md) covers nine, including prepared state, stale measurements and a keyboard-only repair.
- [Volume IV](IV.md) covers four, including exact rounding and active delay history.
- [The reader and CI](READER.md) cover I.16 and four publication criteria.

## Disposition

Each row belongs to PR #54. The last column links the implementation
commits to the independent evidence. IDs omit the `AUD-54-` prefix.
SEC-03 concerns two distinct operations. The original audit packet retains
the separate reviewer reports, dissent and exploratory scripts.
All rows await the human owner's disposition. No risk acceptance or
baseline approval is implied.

**25 criteria passed re-review for the draft. SEC-05 remains open for
distribution.** The local renderer inventories fonts and includes the
notice. Reader uploads are disabled. Only the owner can authorize a
distribution scope after the [asset and release review](../../../../tools/READER.md#distribution).
No license decision was made.

| Severity | Scope | Reports | Criterion | Fix and recheck |
|---|---|---|---|---|
| High | I.10 | CPP-01 RUST-02 EDIT-01 | Grade the learner’s actual function with a spare-capacity vector. Reject clone-and-replace even if output and capacity look correct. | [c8b2fec](I-II.md) |
| High | III.18, III.23 | DSP-01 INT-01 CAT-01 UI-01 JIT-03 SEC-03 | Isolate validated plan parameters, IDs and channel counts. Mutating returned objects must leave the prepared stream unchanged and unable to accept partial frames. | [6cb59a7 + d92e530](III.md) |
| High | I.16 | RUST-01 VER-01 | Show the consuming calls and diagnostic line. Fail a build that labels only lines 2–9 as the error. | [e5b0e9b](READER.md) |
| High | IV.18 | DSP-04 JIT-01 VER-04 | Require input 2, outputs 1 and 0 in subnormal units and no replacements. Add a normal-level control. Reject reversed gains, truncation and flushed inputs. | [1016830](IV.md) |
| High | Distribution only | SEC-05 | Document embedded assets, applicable notices and the scope of approval for draft uploads. Gate further distribution on that evidence. This does not block local review. | [17b8068 + 262d827](READER.md) |
| Medium | II.01, II.08 | CPP-03 RUST-03 | Introduce argument-position impl Trait, the implicit Sized bound and its relaxation before use. Contrast the two call sites and loan durations. | [96d094d](I-II.md) |
| Medium | II.01, II.05 | CPP-02 VER-02 EDIT-02 | Tag the last mono sample and first right sample. Reject both off-by-one edits on single-frame and longer buffers. | [939e5c1](I-II.md) |
| Medium | II.06 | DSP-03 | Combine spectral checks with a signed startup and reset trace. An extra frame of delay must fail. | [60a3177](I-II.md) |
| Medium | II.09 | RUST-04 | Reject a Sync-for-Send substitution using a positive control that only meets the intended bound. | [96d094d](I-II.md) |
| Medium | II.13 | CPP-04 | Expose the link inspection evidence before removing the temporary image. | [db23d81](I-II.md) |
| Medium | III.01–03 | CPP-05 EDIT-03 | Explain async handling and requests before the first edit. Trace revision effects for all five requests. Distinguish the local rehearsal from the host trial. | [83ef225 + e5b0e9b](III.md) |
| Medium | III.24 | DSP-02 INT-02 UI-02 VER-03 SEC-01 | Retain private acquisition evidence and a binding epoch. Reject a stale reply after switching ports twice or editing the returned label. | [9e0cc87](III.md) |
| Medium | III.28 | RUST-06 JIT-04 SEC-03 | Reject absent and duplicate field IDs before Rust export. Test a valid two-delay tree. | [a2adab0](III.md) |
| Medium | IV.08 | RUST-07 | Assert both signs of zero explicitly. Initializing the delay to negative zero must fail the local lesson. | [f1afb2b](IV.md) |
| Medium | IV.12–13 | CPP-07 EDIT-04 | Move the linked C-convention witness after the calling-convention briefing or teach that briefing earlier. | [dcbc2ce](IV.md) |
| Medium | III.12–15 | CAT-02 | Require asymmetric stereo input and drain tags. A shared delay line must leak a tag and fail this check. | [26238d7](III.md) |
| Medium | III.08, III.19 | UI-04 SEC-02 | Name exhausted IDs separately from revisions and demonstrate recovery after a maximum-ID import. | [29e6c03](III.md) |
| Medium | IV.34 | JIT-02 | Keep a quarter-scale sample in flight at the successful swap. Reject carrying the previous plan’s state and preserve the rejected-edit continuation. | [a15af50](IV.md) |
| Medium | Publication | VER-05 | Bind every excerpt to a separate reviewed test inventory. Before release reject wrong anchors, omitted excerpts and altered indentation. | [e5b0e9b + 55efdcb + a37ad75](READER.md) |
| Medium | CI | VER-06 | Before release include curriculum changes and missing or stale reader runs in the required result. Keep untrusted permissions restricted. | [262d827](READER.md) |
| Medium | Readers | SEC-04 | Identify PR downloads as untrusted previews before the first command. Direct readers to independently reviewed source for local execution. | [262d827](READER.md) |
| Low | I.26 | DSP-05 | State the finite drain rule. Demonstrate PCM silence with a nonzero binary32 tail. | [8aa33d1](I-II.md) |
| Low | II.13 | RUST-05 | Check the selected Cargo graph and consumer. Reject an injected standard-library dependency. | [db23d81](I-II.md) |
| Low | III.16 | CPP-06 | Capture the displayed revision separately. Identical session bytes can occur at different revisions. | [26238d7](III.md) |
| Low | III.11 | UI-03 | Use only keys for the repair and undo in the committed walkthrough and compare the resulting session with drag. A separate review probe already succeeds. | [209c980](III.md) |
| Low | III.01 | EDIT-05 | Show how to extend the driver input by one zero. The fifth output should be −0.125. The CLI accepts only a grouped expression. | [83ef225](III.md) |

## Follow-up checks

Re-review found that LLVM could emit an alias when IV.13 was edited.
The inspector now diagnoses a missing body directly. Integrated PDF
verification also exposed out-of-order list numbers from Poppler at
the IV.34 page break. The verifier now recognizes a consecutive run
of trailing list markers when comparing prose. Code still goes through
line and position checks. Appending IV.35 or disabling a pinned Rust test
also failed the revised checks after the reviewer demonstrated those gaps.

## Integration replay

The commands below ran on x86-64 GNU/Linux with Rust 1.88.0, Python 3.12.14,
Node 24.22.3, Chromium 156.0.8078.79, Playwright 1.62.1, Pandoc 3.1.11.1,
WeasyPrint 66, Poppler 25.03 and mdBook 0.4.52. Use an independently
reviewed checkout and the [documented prerequisites](../../../../book/README.md).
Browser checks require the separate local harness. Use fresh output paths.

```bash
bash tools/check-rust.sh
rustfmt --edition 2024 --check --config skip_children=true pilot/{checks,starter,guide,solutions}/*.rs
python3 pilot/run.py verify
python3 foundations/verify.py
bash book/volume-2/verify.sh
node book/volume-3/check.cjs
node book/volume-3/browser.cjs
bash book/volume-4/verify.sh
output=$(mktemp -d)
python3 tools/tour.py --save "$output/relay.wav"
python3 tools/tour.py '((gain(-3)|delay(1))|delay(2))' --save "$output/compared.wav"
```

The Volume I replay ran
on `db23d81`. At `ed26fac`, II passed 20 probes in both profiles and six
repair checks, III passed 30 probes and Chromium, and IV passed 34 tests
in both profiles. The comparisons matched across 950,402 control frames
and 950,403 edited frames. The pilot checks and all four chapter sites
passed on `55efdcb`.

```bash
python tools/reader_tests.py
python tools/reader.py
python tools/proof.py
python -m unittest discover -s tools -v
python tools/chapters.py
python tools/edition_tests.py
python tools/edition.py
python tools/edition.py --offline
(cd target/edition && sha256sum --check Rust-for-Audio{,-offline}.sha256)
```

Eight reader tests and 26 proof and gate tests passed at `ed26fac`.
The integrated candidate passed 11 collection tests and 1,769 text checks
in each edition. The local run cannot establish branch protection or
release provenance. See the PR checks for hosted execution. Human pacing,
installed WebKit, device behavior, live replacement and generated native
Catenae execution still need separate evidence.
