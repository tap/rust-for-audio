# F01 · Catenae native semantics and permissions

**Local feasibility result, pending independent and owner review.** On one Linux target the pinned C++17 library can execute the forms below with predictable sample counts, routing and timing. The proposed grammar needs two distinctions. Ordinary serial composition loses grouping in its C++ type. A chunk limits the size of each internal call, whereas an FFT hop accumulates input across calls. Preserve grouping in the project tree and keep a fixed-block adapter separate from chunking.

This addresses [F01](../../docs/FEASIBILITY.md#f01--native-semantics-and-permissions), R3/R7, AUD-CAT-01/03/04, and the C++ portion of [V08/V13/V17](../../docs/VERIFICATION.md). Evidence targets II.01–08 and II.18–19. It informs III.12–17, III.27 and IV.02–09. No editor, generator, bridge, JIT, real-time or release support follows. Keep **all native export disabled** until the corresponding combinations, mappings and permissions pass their own gates. ADRs 0003/0004/0008–0010 remain pending.

## Rights by operation

The owner authorized local inspection and native tests for this experiment. [Catenae at d98523026da5c09570cbcccb02450ed704ae1dd9](https://github.com/tap/catenae/tree/d98523026da5c09570cbcccb02450ed704ae1dd9) is the sole candidate. Its [NOTICE.md, lines 1–21 and 186–215](https://github.com/tap/catenae/blob/d98523026da5c09570cbcccb02450ed704ae1dd9/NOTICE.md#L1-L21) records an undecided license and separate MIT provenance for carried material. Preserve that inventory, including its precise DspTap, SampleRateTap, TapTools and MuTap revisions, with any future rights review. Those notices confer no general license to Catenae.

| Operation | Authorized scope for this run | Other use |
|---|---|---|
| Obtain and inspect source, headers, tables, notices and scripts | Owner and specifically authorized local investigators using a separately obtained checkout | Reader access requires its own authorization |
| Generate, compile, link and run | Same investigators, local offline C++ test only, including generated configuration, header copies, amalgamation, handler, objects and executable | No distribution approval |
| Hosted tests or builds | None established | Required native CI remains pending |
| Cache inputs or results | No reuse assumed, disposable local build only | No shared, hosted or release cache |
| Diagnostics, logs and disassembly | Private local inspection only | Exclude from reports, artifacts and hosted logs |
| Quote or reproduce upstream text, code or data | No excerpts included | Exclude unless separately cleared |
| Redistribute source, generated files or linked binaries | None established | Exclude, pending owner review, F04 and V17 |
| Report findings | Original test code, source locations, analytical predictions, digests and summary for owner review | Book and project code licensing remains open |

## Reproduce locally

Eligible investigators need a trusted local Git clone of the pin, a trusted toolchain and private local temporary storage. Verify entitlement before acquisition. Do not put the clone inside this project. From the project root in Bash, with the clone at the adjacent path used here, run these offline commands.

```bash
bash -n tests/f01/run.sh
bash tests/f01/run.sh ../catenae-f01
```

[run.sh](run.sh) checks HEAD, then verifies the SHA-256 of a Git archive of the committed build inputs before extraction or execution. Uncommitted changes in the upstream checkout are ignored. Git archive bytes can vary with tool version or attributes. Investigate a mismatch before proceeding. A present `CI` variable stops the script as a precaution. The script creates an isolated directory under `/tmp`, restricts file permissions, prints local hashes, inspects the arithmetic witness and removes its temporary tree on exit. Keep terminal output local. The expected final test marker is `F01 local checks passed`. A failed precondition, build, assembly check or assertion exits nonzero.

Build recipe follows upstream README.md under *Using it* and scripts/amalgamate.py lines 58–91. The audit level uses the trapping failure handler and the bundled FFT engines for all types. Explicitly disable flush-to-zero. Compile the amalgamation, original [native.cpp](native.cpp) and handler with GCC C++17, `-march=x86-64 -O2 -fno-fast-math -ffp-contract=off -frounding-math`. The caller and handler also use `-Wall -Wextra -Werror`. No package manager, lockfile, download, optional SDK, or prebuilt Catenae library is involved.

## Contract used by every fixture

Source references below are relative to [include/catenae at the pin](https://github.com/tap/catenae/tree/d98523026da5c09570cbcccb02450ed704ae1dd9/include/catenae). All stimuli are deterministic. Time starts at host frame zero at 48 kHz. External ports use interleaved binary32 values in [−1,1], stride one sample for mono or two for stereo. Each input call contains positive whole frames, at most 128 across the trace. Except for the raw FFT case each call returns one output frame per input frame. Use phase zero and host-frame units unless specified.

- **Ownership.** A single thread owns the configuration, one initialized state and workspace, and disjoint typed input and output vectors. No external overlap or retained audio views are needed. Reuse the same storage across calls. Internally compatible stages may reuse a buffer. Treat the FFT spectrum specially as noted below. See chain.h 85–107, 1214–1265, 1326–1359, 1840–1869 and stage_traits.h 690–701.
- **Entry.** `valid` checks the fixture schedule, channels, frame completeness, output capacity and integral compensation before processing. Types enforce fixed joints. `rejection` exercises a partial stereo frame, short burst buffer, excess scheduled input and fractional alignment. No invalid calls enter the library. Boundary failures invoke a nonreturning handler. Dynamic processing returns a frame count. See chain.h 1148–1152, 1477–1506, check.h 44–99 and repository-root src/handler/trap.cpp 22–25.
- **Reset and drain.** Each measured run resets, processes five frames at +0.25, then resets again before the trace. Verify all call counts and the concatenated output including continuation and drain. Exact flush feeds zero input until the remaining count vanishes. A zero output count alone need not indicate completion. Check the requested zeros and emitted frames separately. See chain.h 1430–1446, 1609–1622, 1649–1652, 1803–1837 and 2122–2133, detail/arrival.h 98–110.

## Semantic matrix and independent predictions

Each row names the test in [native.cpp](native.cpp). Derive the expected traces from the stimuli and formulas here, independently of Catenae's routing, internal buffers and output counts. Absolute tolerance is zero for dyadic arithmetic and channel tags including the dry mixed-rate channel, 2 × 10⁻⁷ for FFT and the resampled wet channel, 5 × 10⁻⁷ for recursive decay. Counts and placement are exact. The compared value is a linear sample. These are small deterministic fixtures with no randomized coverage.

| Form and fixture | Pinned source lines | Prediction checked on the local target |
|---|---|---|
| Gain, fixed delay and both serial groupings · `serial` | gain.h 113–192, 210–239. delay.h 35–97. chain.h 2255–2279 | Each grouping compiles to the same flattened type. The first mono gain starts at ½, jumps to 1 before host frame 3 and retargets to ½ over two frames before frame 4. The applied levels at 3,4,5 are 1,¾,½. A silent two-frame ring precedes a constant ½ gain. Seven samples of +½ yield [0,0,⅛,⅛,⅛,¼,3⁄16,⅛,⅛] including two drained samples for calls [3,1,3] and [1,2,1,1,2]. Without edits a 12 kHz sine at ½ peak has ⅛ peak and π phase shift. |
| Chunk limit · `chunks` | chain.h 1148–1151, 1449–1464, 2170–2176, 2304–2322. one_to_one.h 44–94 | An identity stage copies seven signed tags [+1,−2,+3,−4,+5,−6,+7] / 8. Its separate bounded log records run lengths after the reset probe. With `with_chunk<4>`, [7] yields [4,3] and [2,5] yields [2,4,1]. Both must preserve the input bits exactly like the default chain. Reject a substituted schedule or a replay of early samples in either final piece. No padding, tail or carry. No `with_block` API was found. |
| Segmented FFT finite impulse response · `bursts` | fir_design.h 452–458. fft_fir_design.h 119–149, 180–193. fft_fir.h 93–135, 148–213 | Convolve [½,0,−¼,0,0,¾,0,0,¼] directly with [¼,½,¼]. Linear-phase latency is one frame, separate from waiting for the fourth frame of a hop. Calls [3,1,2,3] emit [0,4,0,4]. Seven zeros complete eight more outputs. The caller keeps the design spectrum alive through all uses, checks design success, and supplies separate preparation scratch. State holds the partial and previous hops. |
| Frame synchronization · `bursts` | steady.h 58–108, 134–149, 169–191, 242–261 | Wrap that 1:1 bursting stage. The queue starts with three zeros, adding three frames for four total latency. Scratch holds a burst. Every call emits its input count. Both the split and whole run yield three zeros then the same convolution including ten drained frames. Resetting after frame 2 discards the remainder and must fail the comparison. |
| Parallel channel groups · `routing` | fwd.h 120–128. parallel.h 66–105, 126–152, 192–233, 250–271 | Left gain ½ and right delay 2 keep distinct channels. Default type alignment adds two frames of delay after the gain. Stereo input tags L(0,+½), R(1,−¼), L(4,+⅛), R(5,+¾) produce only L(2,+¼), R(3,−¼), L(6,+1⁄16), R(7,+¾) including two drained frames. Calls [1,3,2]. Swapping channels must fail. A silent input after reset must remain silent through drain. Separate branch state, delay line and gather/scatter scratch. |
| Planar section · `routing` | planar_section.h 49–100, 120–158, 180–209 | The same interleaved input runs through a common mono gain ½ then delay 2 on each channel. Expect the same left tags as above, with R(3,−⅛) and R(7,+⅜). One state per channel and sequential workspace reuse preserve isolation. Ports remain interleaved. |
| Rate conversion and aligned parallel · `mixed_rate` | oversample.h 43–119, 165–180. resample.h 235–281, 403–480, 527–539. nyquist_tables.h 282–296. Repository-root tools/tablegen/nyquist_tables.cpp 79–146 | Calls [1,2,2] at host rate. Left unity gain, right 2× oversampling around a three-local-frame delay. The pair's latency is 21 host frames. The dry +½ impulse at 0 emerges at 21. The wet −¼ impulse at 1 has symmetry center 22. Check every sample including 41 drained frames and reject both a one-step binary32 reduction of the dry tag and a one-frame shift of the wet channel. |
| Feedback · `feedback` | dc_blocker.h 67–109, 126–144 | Mono DC blocker from zero, calls [1,3]. Set p = 0.999. For input +¼ over four frames expect 0.249875 pⁿ until frame 4, then 0.249875 (p⁴ − 1) pⁿ⁻⁴. Compare 13,809 flush samples in bounded pieces, requiring final magnitude below 10⁻⁶. Input and output history persist. Latency is frequency dependent, so no automatic alignment is claimed. |
| Offset, gain and arithmetic · `arithmetic` | offset.h 65–108. gain.h 142–192, 230–239. one_to_one.h 71–94 | No tail or delay. Signed zero, operation rounding and underflow predictions below. |

### Clock and filter calculation

The tested converter starts with zero history and phase zero. A host frame h supplies local positions 2h and 2h+1 at 96 kHz. The decimator selects even local frames beginning at zero. Each 39-tap filter adds 19 local frames. Before compensation the path delay is (19 + 3 + 19) / 2 = 20½ host frames. Reject direct whole-frame alignment of this bare path. The oversampler inserts one more local frame and the parallel wrapper delays the dry side by 21 host frames. Input padding is 20 frames of interpolation history plus (3 + 1 + 38) / 2 frames for the delays and decimator. Filter delay describes the symmetry center, distinct from the first response.

The predictor calculates the 39-point half-band response H in double precision with a Kaiser window (β = 0.1102 × (74 − 8.7)), central tap one and other odd-index taps zero. Normalize the even-index windowed sinc taps to sum to one. Use the standard modified Bessel function and direct convolution, with no native coefficient or scheduling calls. The wet prediction at host t is −⅛ times (H ∗ H)[2(t − 1) − 4], zero outside support. The factor includes decimator scaling. Neither arbitrary ratios nor fractional event times are covered.

### Arithmetic and controls

Require binary32 nearest-even and gradual underflow on this thread, checking the rounding mode and x86 MXCSR rounding, flush-to-zero and denormals-are-zero bits. Separate multiply and subtract in (1 + 2⁻¹³)(1 − 2⁻¹³) − 1 must give +0, including through native gain and offset. Explicit fused multiply-add predicts −2⁻²⁶. Inspect the separate witness function for a scalar multiply followed by subtraction. Halving 2⁻¹²⁶ gives the subnormal 2⁻¹²⁷ and halving −0 preserves its sign. An original caller policy replaces NaN, both infinities and +1.5 with zero, counts four replacements, and preserves the following +½ through a two-frame delay. This exercises caller-side recovery only.

## Revision after [review #7](https://github.com/tap/rust-for-audio/pull/7)

The earlier probe encoded run length in the samples and exceeded the stated range. Its schedule observation stands, but that encoding violates the split invariance required by CAT-STAGE-012 and CAT-CHAIN-003/010 at the pin. The revised probe separates observations from audio. A stack-owned trace outlives every copy of its stage. Only the single-threaded test writes it. The trace is cleared before the first measured call.

The runner copies only the caller translation unit into private storage. It clears compiler include environment overrides and checks GCC's caller dependency list against the verified header directory. To replay the shadow-header control from the project root, copy the runner and caller to an empty temporary folder and place a file containing an unconditional preprocessor error at `catenae/dc_blocker.h` beside those copies. Run the copied script with the same authorized absolute clone path. The planted file must never be selected. Both the normal and shadow-header replays passed and matched all eleven file digests. The original archive and compiler trust assumptions still apply.

## Run record and V17 inventory

2026-12-21 UTC, project baseline `393fde476d261b9666bfc52bf60f256cb1e9d413` plus the content-identified fixtures below. The replay commands above ran from the project root on Debian 13 x86-64, Linux 6.18.64, GCC target `x86_64-linux-gnu`. No audio device was used. All rows passed locally. The isolated witness contained `mulss` followed by `subss`. The controls rejected the wrong schedule, lost history, swapped channels, mistimed wet path, invalid shapes and fractional compensation.

During development, two link attempts ran before the core object was ready and failed. Building the core first, as in the replay, resolved it. Additional local controls from the same root were `bash tests/f01/run.sh .` (wrong HEAD, exit 1) and `CI=true bash tests/f01/run.sh ../catenae-f01` (guard, exit 2). Running a temporary copy of the script with the leading digit of the expected archive digest changed from f to a stopped at checksum verification (exit 1). These are local rejection checks only.

**Build-only tools.** Git 2.56.1, Python 3.12.14 with standard library, Bash 5.2.37, GNU tar 1.35, coreutils 9.7, findutils 4.10.0, mawk 1.3.4 (20250131), Debian g++-14 and development headers 14.2.0-19, binutils 2.44-3 including GNU ld, glibc development package 2.41-12+deb13u4. The archive covers scripts/amalgamate.py, src, include, tools/config/config.h.in and NOTICE.md. The generated core combined 26 sources. No third-party FFT backend was selected.

**Local link.** Debian libstdc++6 and libgcc-s1 14.2.0-19, libc6 2.41-12+deb13u4 including libm and loader, plus the kernel-provided virtual shared object. Consult the per-package notices at `/usr/share/doc/<package>/copyright`, including the GCC Runtime Library Exception and glibc's component-specific terms. No inputs or products from this build ship. The hashes identify this run only. They do not certify that another toolchain or host is trustworthy.

| Input or temporary output | SHA-256 |
|---|---|
| run.sh | `2dbdff29d523734209f1fc8193dd6e0c0764d59c2f515140f7bcffc4798e0cbd` |
| native.cpp | `a8567e4b36f9002e8d176e2155b633cf01f3e2831046b62717a68f7e030738f8` |
| input.tar | `f66a0b83bede647c74a1586db01ac69e29826c86eb4d750eac4ec978ba56092a` |
| build/catenae.cpp | `02d9ffe52a8e30869c59336e6cdd8bd19dd418f28285a77f59d1bf4ebb66db06` |
| build/include/catenae/config.h | `71b3946e06fc115682a9ee0ca0a209aff88e102b2d0baf8d2f066864d3984912` |
| build/check_failed_trap.cpp | `a60c1e882636254377a4388bbedb57d02a8ef37c25575628a16af79fa3d0948f` |
| libstdc++.so.6 | `972bb2a18b71140dab0240f8a1f68ab3fb1d56bcd4c4f824a91b70888faf5a00` |
| libm.so.6 | `6d567d53e895273ca14a1f9dc164fc6c8d39aed2f60aa46a733c2784228915f3` |
| libgcc_s.so.1 | `30c61ab012a4241bed033725a09b61f5fdd3bb7df95ee852d0b096520524c7af` |
| libc.so.6 | `9792e3cbb541c8f44c7acf5f14f4022ea62998ecc787d326bed4d8b6547dfd92` |
| ld-linux-x86-64.so.2 | `c8438e4fde1934e61c88311633f00949ff645d5c04cdb8671fa3d78164d2f307` |
| native (local executable) | `bb47fd7d2904298cac2dbd566729abe0e338f86d772fea54752404a0f51dc514` |

## Remaining gates

Treat only these combinations, schedules and tolerances as measured. Unsupported cases include the proposed fixed-block form, caller-managed parallel alignment, external planar ports, other rates, arbitrary nesting, additional control paths and generic export. A declaration in the headers alone gives no execution evidence. The independent arithmetic check samples one expression and one processor environment. It provides no exhaustive instruction audit. No sanitizer, target matrix, or independent contract review ran.

V01–07 and V16 concern other project work. V08 covers the named fixtures only. V09–12, V14–15 and the Rust side of V13 need later authorized work. V17 remains open for owner permissions, independent supply-chain review, hosted and release isolation and full distribution inventory. No change to candidate licensing or platform policy is implied.
