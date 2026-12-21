# F04 · Static caller and ownership rehearsal

**Generated calls remain blocked.** Two local experiments address parts
of [AUD-TGT-02 and AUD-TGT-03](../../docs/audits/target/REVIEW.md#admission-blockers)
for R5, IV.20–23 and IV.26–28, partial V08/V10/V14. The C executable
contains only ordinary ahead-of-time code. A separate Python model has
no executable addresses or callable entries. Neither qualifies a target.

## Replay

2026-12-21 UTC · base `36980427c5b1ce0668808f87d10b9e02368d22f5`,
caller `82f2e9f5451f58a8bccaef2cc9449bef89817751`,
model `1320490150ac18e5fe804317eee27383f640da52`.
Debian 13.7 x86-64, Linux 6.18.64, GCC 14.2.0-19, binutils 2.44-3,
glibc and development archives 2.41-12+deb13u4, Bash 5.2.37,
mawk 1.3.4.20250131, coreutils 9.7, diffutils 3.10 and CPython 3.12.14.
Use trusted local tools. See Debian package copyright files and
[Python terms](https://docs.python.org/3.12/license.html). Keep the
static executable local. No distribution or CI approval.

From the repository root, in Bash, run separately after selecting
Python (here `source ../pr-reviews/env.sh`). No device, network, LLVM,
Catenae, tracing or privilege change needed.

```bash
bash -n tests/f04/caller.sh
bash tests/f04/caller.sh
python -ISB tests/f04/lifetime.py
python -ISB tests/f04/preflight.py
CI=true bash tests/f04/caller.sh
bash tests/f04/caller.sh extra
```

Expected and observed statuses were 0, 0, 0, 0, 2, 2. Six lifecycle
and four existing preflight tests passed. Compare runner and source
hashes printed by the [runner](caller.sh) with the tested checkout.
The temporary executable SHA-256 was
`fa48dd98b348f4318d4128d46fc1a4a24048554e614715eb018a6be3aa09af35`.

## Which static function did the caller reach?

The [C17 contract](entry.h) uses the host System V ABI, one float
argument by value and a float result, no buffers or retained pointers.
[Caller](caller.c) and [entries](entry.c) build separately without link-time
optimization, at -O2 for baseline x86-64 using SSE, with
[contraction and fast math disabled](https://gcc.gnu.org/onlinedocs/gcc-14.2.0/gcc/Optimize-Options.html).
The runner requires no ELF interpreter or dynamic segment and a
read/write stack header. It checks the order of selected scalar
mnemonics in three functions, without auditing all instructions.

The single test thread required CPUID FXSR/SSE/SSE2, nearest rounding,
masked SSE exceptions and gradual underflow. Initial MXCSR was
`00001f80`. Test four simulated register changes separately (flush
outputs, zero subnormal inputs, round down, unmask invalid operation).
Actually switch to downward rounding in the disposable process and
restore the environment. That denial plus stale owner, unknown request,
wrong ABI version, null pointer and swapped pointer left the input
unchanged and both entry counters zero. No incompatible call was made.

| Stimulus | Predicted and observed binary32 bits (hex) |
|---|---|
| ½ through gain then offset, mulss then addss | 3/8 · `3ec00000` |
| ½ through offset then gain, addss then mulss | 5/16 · `3ea00000` |
| (1 + 2⁻¹³)(1 − 2⁻¹³) − 1, mulss then subss | +0 · `00000000` |
| Same inputs to explicit fmaf outside both entries | −2⁻²⁶ · `b2800000` |
| Half of 2⁻¹²⁶, 2⁻¹²⁷ and −0 respectively | `00400000`, `00200000`, `80000000` |

The separate product rounds to one before subtraction. Each selected
entry advanced just its own counter. **AUD-TGT-BIND-01** added an
exact completion record, empty stderr and successful status requirement.
Empty and unrelated status-zero controls failed. In a private copy of
the four caller files, inserting `return 0;` immediately inside main
still passed the mnemonic checks but the revised runner exited 1.

## Can denied or stale work displace the current owner?

[lifetime.py](lifetime.py) serializes one action at a time. Reserve at
most three owners, each with initialized model state and one symbolic
4 KiB page (12 KiB total page charge). Twenty-seven cold denials cover
owner identity, missing reports, pending, failed or lazy bindings,
a remaining import, permission, page identity, protection and aliases.
Require matching writable and sealed observations for the same
reservation. Recheck the sealed page on each symbolic borrow. A lost
protection or unknown alias closes entry. No system calls change pages.

A failed replacement preserves the old owner's borrow and permits a
fresh borrow. A late result cannot replace its successor. **AUD-TGT-BIND-02**
reproduced a failure with A selected and B and C pending. Rejecting D
at capacity originally allowed C to replace A. As in [F05](../f05/README.md),
advance the desired identity before checking capacity. Now both B and C
are stale, A remains selected, and request five can reserve after cleanup.

Stop closes new work. Pending owners still need completion, retired
owners need their exact borrow token returned, and cleanup must record
quiescence, state destruction, finalization, unbinding and removal in
order. Missing removal review holds capacity. The positive review flag
is a synthetic input. No real removal is authorized.

Both local review findings were independently rechecked. The reviewer
ran the model and checked arithmetic predictions without running C.
The model assumes accurate reports, a single session and unbounded
Python integer IDs. It cannot establish continuous protection, real
alias absence, thread safety, partial construction cleanup or an audio
continuation. Actual loader provenance, binding, generated ABI, runtime
memory policy and lifetime remain open. No Rust, book, device,
installation or release changes or checks.
