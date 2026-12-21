# RFC-0001 independent re-review · Lens 3 · DSP and real-time audio

**Ready for owner review** · 2026-12-21 UTC · Candidate `195356c3a63d35ab6d1902e328839ef91ba9b6e6` against `04dacdcc8dae344bd2b2b98859dbc5adda0d2496`.

I compared all five original counterexamples in `docs/audits/0d07bcd/DSP.md` with the revised acceptance criteria. Locations below are relative to `docs/`. I found no residual planning gap in this lens. Owner disposition and execution evidence remain pending for each ID.

- **AUD-DSP-01 · High · Plan addressed.** [`ARCHITECTURE.md:70–76`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L70-L76), [`FEASIBILITY.md:39–47`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L39-L47), [`VERIFICATION.md:79`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L79). Continuous refill cannot excuse inspecting more than the cap, including rejects. Splits are bounded. Full retirement queues defer installation. Qualification combines maximum work and completed transitions at the shortest admitted period and rejects over-budget traces.
- **AUD-DSP-02 · High · Plan addressed.** [`ARCHITECTURE.md:113–115`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L113-L115), [`FEASIBILITY.md:41`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L41), [`VERIFICATION.md:77`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L77). Disposable probes isolate history. Playback after reset must match a fresh instance through the buffered tail. A delay retaining the final probe sample must fail. Migration needs uninterrupted continuation as its comparison.
- **AUD-DSP-03 · High · Plan addressed.** [`ARCHITECTURE.md:80–88`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L80-L88), [`FEASIBILITY.md:47`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L47), [`VERIFICATION.md:66–73`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L66-L73). An interpreter exceeding its own budget cannot replace A. Cold failure leaves playback stopped. Tests require correct status, surviving history and offline rendering.
- **AUD-DSP-04 · Medium · Plan addressed.** [`ARCHITECTURE.md:66–68`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L66-L68), [`92`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L92), [`FEASIBILITY.md:15–17`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L15-L17), [`VERIFICATION.md:52–54`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L52-L54). Channel layout and host clocks are explicit. Three frames at double rate add 1.5 host frames. Unsupported alignment requires rejection. Tagged impulses, boundary events and schedule-specific predictions expose swapped channels and illegal reblocking.
- **AUD-DSP-05 · Medium · Plan addressed.** [`decisions/README.md:14`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/decisions/README.md#L14), [`ARCHITECTURE.md:121–123`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/ARCHITECTURE.md#L121-L123), [`FEASIBILITY.md:27`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/FEASIBILITY.md#L27), [`VERIFICATION.md:55–56`](https://github.com/tap/rust-for-audio/blob/195356c3a63d35ab6d1902e328839ef91ba9b6e6/docs/VERIFICATION.md#L55-L56). The exact product 1 − 2⁻²⁶ rounds to one in binary32. Strict subtraction gives +0. Fusion leaves −2⁻²⁶, detectable despite waveform tolerance. Tests also cover gradual underflow, nonfinite inputs and feedback recovery.

## Checks and limits

At the checkout root, Bash 5.2.37, Git 2.56.1 and GNU coreutils 9.7.

```bash
git rev-parse HEAD 04dacdc
git status --porcelain=v1
git diff --check 04dacdc HEAD
git ls-files | wc -l
```

Both revisions matched. Status and whitespace checks were clean. Reviewed 27 Markdown files. O2, O3 and O5 remain open. No F01–08 spikes or V01–17 implementation checks ran. This draft lacks pinned native sources, runnable fixtures and a qualified device profile. Arithmetic above is analytical.
