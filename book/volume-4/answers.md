# The Audio Compiler · Worked answers

Use the [lab](README.md) first. Retain your initial predictions and distinguish the observations of the local Rust harness from the separate native experiments.

## IV.01 · What survives a compile error?

Halving the multiplier gives 0, 0, ⅛, −1/16. The delay retains previously scaled samples, while the multiplier has no memory. The test rejects the changed gain against the original trace. Retain the whole active instance until a valid replacement can take over.

## IV.02 · When does punctuation change a graph?

The grouped result begins with silence followed by −¼ and +⅛. The bare chain leaves a bar at offset 8. Catenae type identity alone cannot reconstruct the original grouping. A backend must support and be authorized for each exported combination.

## IV.03 · Put the cursor where the repair belongs

The missing separator is byte 8. After reading 0 in the first spelling, byte 6 must close the stage, so 4 fails there. Negative zero fails at byte 6 and plus fails at byte 5. Consuming exactly one digit enforces canonical width indirectly.

## IV.04 · Give a composition two children

The first left child is a pair and the second is a gain. Both lower to gain, delay, gain. Identical visible gains can exchange editor IDs without changing a single character. Structural equality of this export cannot establish session identity or authorize migration.

## IV.05 · Write the stream contract before the loop

The invalid samples become zeros. Two replacements are counted, and the five outputs are 0, 0, 0, 0, ¼. A summing stage could reach ±2 FS on two legal inputs. The transfer bound must then account for intermediate levels and failure containment.

## IV.06 · Prove a bound before allocating state

Use sixteen eight-frame delays below four levels of binary composition. The root-to-leaf depth is five. Range validation blames the start of the delay at byte 9. Syntax faults can occur inside a token. The repaired chain gives 0, ½, −¼, 0.

## IV.07 · Replace a tree with a score

The ring ranges are [0,2) and [2,5). Both histories survive the end of every frame. If the second ring also starts at zero, the first writes the impulse there and the second reads it immediately at frame zero. Correct output cannot contain it before frame five.

## IV.08 · Follow the dependence, even through zero

With negative gain, the first order emits +0 (hex 00000000) and the second emits −0 (80000000). Both then emit −¼. Negative initial history reverses both signs. The first startup assertion fails even though the two sequences still differ in bits.

For the gain change from ½ to unity, scaling before storage records ¼, which emerges unchanged. Scaling after the ring stores ½ and uses the new unity gain on emission. The same constant-gain transfer function gives different control timing.

## IV.09 · How long does a sample live?

Five slots span indices 0 through 4, so the pulse is still in flight. Five local frames at twice the rate mean 2½ host frames. No integer delay alone compensates. A real rate adapter must include converter delays, phase and its fractional-alignment policy.

## IV.10 · Which instructions can disappear?

Both mutations remove the zero multiplier. The expected two-operation plan is the earliest witness. Even replacing the entire path by a positive-zero generator would fail the signed-zero check on the second call. Restrict elimination to the immutable exact unity operation.

## IV.11 · Which machine does the IR describe?

Check the calling convention, available instructions, target byte order and floating-point environment. A Rust unit test examines the running process. A separately emitted module can describe another machine. A spelling check alone cannot establish ABI compatibility.

## IV.12 · One use, one definition

In `iv_12_ssa` the local product rounds to one, so subtracting one gives positive zero. Explicit `mul_add` returns −2⁻²⁶. Replacing plain scalar multiply spelling by the fast form violates a policy even on hardware producing the same result. The inspector rejects this mutation. It is a fixture-specific pattern check.

## IV.13 · Fix the calling convention before the first call

A narrow versioned bridge can hide context ownership, destruction and LLVM version details. It still needs separate build and compatibility evidence. The linked `scale` returns ⅛. The linked `witness` returns positive zero. Removing the subtraction makes it return one and fails IV.13. IV.12's local arithmetic still passes, but the separate IR inspection fails. On the pinned build LLVM can make `witness` an alias of `scale` because the bodies now match. The inspector reports a missing witness body before it can check the addition. Both functions use the C calling convention with mangled Rust names. This typed call requires no external symbol lookup.

## IV.14 · Can two gain implementations disagree at silence?

The outputs in order are 80000000, 00000000, 3f000000, bec00000 and 00400000. Another halving produces 00200000. The extra case exercises a subnormal source operand. Reset any temporary edits before subsequent labs.

## IV.15 · How many samples does the pointer cover?

All four sentinels remain −1 on failure. A valid call yields ¼, −⅛, 0 and 0. Stereo requires 1,024 bytes. Check the shape, multiply dimensions with checked arithmetic, then check extents, alignment and disjointness. A trusted owner must separately guarantee allocation lifetime, provenance, initialization and access rights.

## IV.16 · Do two kernels share yesterday's sample?

The probe adds ½ to the newer history position. Without reset it emerges on the second silent tick. A deep copy made after warm-up would faithfully copy the unwanted history. Use a disposable probe and initialize the publication instance separately.

## IV.17 · Where do the C++ headers come from?

The total is 369 despite both individual limits passing. Once the individual lengths are bounded, adding them cannot overflow. A final macro table can miss a wrapper. Compare ordered search roots and actual resolved header digests. Separately inventory the virtual translation unit and libraries loaded by the worker.

## IV.18 · A fused loop can keep two roundings

At +1 FS both paths produce exactly 15/64. One subnormal unit gives zero either way. Two units times 3/8 round from ¾ to one. Multiplying by 5/8 rounds back to one. Combining the constants gives 30/64, which rounds to zero. The first tuple is (2, 1, 0) with zero replacements. In the separate tie check, half a unit rounds to the even count zero.

Reversing the gains preserves the full-scale product but moves the first difference to (6, 2, 1). Six times 5/8 rounds to four, then 4 × 3/8 ties at 1½ and rounds to two. A fused traversal can discard the temporary store and reload while retaining both roundings. Try normal inputs of ±½ and ±1 FS and check for exact outputs of ±15/128 and ±15/64 respectively.

## IV.19 · How many frames are in a vector?

At nine frames the first eight can use packed operations and the ninth remains. A constant input misses many permutations. For delay two, outputs 2 and 3 depend on inputs 0 and 1. The vector must carry those values into its later lanes.

## IV.20 · Can this target execute that object?

A validated expression can survive when its schema and semantics remain valid. Invalidate the object and target-specific cache key. Recheck the requested specialization and host. Preserve old state only within the existing approved instance until a separately validated transition.

## IV.21 · Why a resolved symbol cannot yet be called

Clean up B's failed resources on its worker after proving quiescence. Keep A and its tracker alive. Record the requested generation, failed stage and continuing owner. Silent substitution could pass a sample comparison while never testing B's executable entry.

## IV.22 · Locate the cost before claiming a speedup

A 128-frame period is about 2.667 ms. A median over batches can hide one missed deadline in one call. Require the full admitted workload, a predeclared headroom budget, worst observations, callback distributions and real-device evidence. Keep hosted timings descriptive.

## IV.23 · Which bytes belong to this call?

The shared bytes are 4 through 7. Offsets describe relative layout. Schema, dimensions and declared formats can persist after validation. Recreate actual storage, handles, bindings and executable ownership. A saved address proves neither lifetime nor permission.

## IV.24 · Why did the first note arrive early?

The probed ring returns ½, the fresh one returns zero. Silence eventually hides the difference. Observe the entire startup history at least through the last possible delayed output. Zeroing an opaque object can invalidate internal references or destroy allocation bookkeeping. Invoke its reviewed lifecycle operations instead.

## IV.25 · When should the fader move?

Capture emits ¼ and playback emits ½ on frame one. Frame 102 belongs to the next block. In the F01 retarget example the first of two changes already applies at the addressed frame. A different convention needs a different expected trace.

## IV.26 · Let an obsolete job finish

The stale check runs before examining success or failure. The old answer belongs in history if retained, with its original ID and failure stage. Generation two remains desired and applies ½ to a unit sample. Dropping the stale plan on the control side avoids audio-thread destruction.

## IV.27 · Reserve somewhere for the old kernel

Early installation of 3 returns Full. The active gain is ½. Reclaiming 1 makes room, then installing 3 retires 2. A proven device stop with no reentry and joined readers can authorize cleanup. Without evidence retain ownership under a bound, refuse new work and require controlled teardown.

## IV.28 · Choose the instant a replacement becomes real

The boundary reports NoCandidate and the delayed unit sample still emerges. Track stream epoch, each participating generation, node, port or parameter, and frame or sequence. Mixed data must identify both paths and the transition interval. An old snapshot cannot confirm a newer installation.

## IV.29 · Move history without moving a pointer

Both continuations should produce 0 then ½. With the old samples and a fresh cursor the first output is already ½. A cursor encodes time within the stored sequence. The arrays copy by value, so advancing one instance cannot advance its peer.

## IV.30 · Budget the overlap, then listen on paper

Seven rejects and eight admits the aligned synthetic cost. The three outputs are ½, 0 and −½. A newly inserted unfilled delay can replace the old first sample with silence. To align paths, prefill from real preceding history and account for the resulting latency change outside the fade too.

## IV.31 · What may a cache remember?

Runtime modulation can reuse code with the new value. Changing a display label alone preserves semantics. Changed identity requires rebinding even on a hit. Treat reordered nonidentical children and patched compiler builds as misses. A source digest cannot identify the compiler or included files.

## IV.32 · Optional · When will specialization pay back?

At 100 blocks the benefit just covers cost. At 101 the surplus is three units. A hit can still require binding, initialization, validation and transition. Keep the already approved processor or stay stopped. An economic threshold does not select a fallback.

## IV.33 · Debug a refusal without weakening it

B's completion says nothing about A's readers. In the experiment A still has a read due after B completes. Stop new entrants, establish quiescence for A, finish dependent state cleanup and finalizers while the dependency remains valid, then release it. Data-page evidence cannot authorize executable unloading.

## IV.34 · The note that outlived a bad edit

Request 3 fails and generation 2 emits 0, 0, ¼, −⅛ over the four frames. Resetting on rejection would lose the first ¼. The extra strike then emits zero and leaves a new ¼ waiting behind one silent frame.

Generation 4 starts empty and emits 0, 0, ⅛, −1/16. Carrying over the old ring and cursor would leak ¼ into the second output. With the final gain set to −2, only the last pair changes to −⅛ and +1/16.
