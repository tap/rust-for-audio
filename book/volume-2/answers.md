# Relay · Worked answers

Attempt the numbered probes first. Compare the [tested repairs](exercises/solution.rs)
with your own file and the [alternative mistakes](exercises/wrong.rs).
Look at which sample exposes a wrong assumption, even when the overall
shape seems plausible.

## II.01 · A fresh ring

Both calls to `process` compile. The `Gain` specialization can call
its implementation directly. The `dyn Stage` specialization uses
the trait object's method table. Restoring the implicit `Sized`
bound excludes only the latter because it applies to the referent.

The reset discards +½. Two zeros then return two zeros. Without reset,
the second zero retrieves the impulse. A gain has no previous sample
to discard, so resetting it leaves its multiplier intact.

Set the monitor multiplier to 0.5. The four levels become +¼, −⅛, 0
and +1/16 FS. A quarter-gain edit gives +⅛ on the very first sample.
Stopping one sample early leaves +⅛ at the end and all of −⅜ on
the one-frame call. The empty slice drives no ticks.

## II.02 · Order and grouping

Both groupings apply the same ordered operations at each frame. The
initial silence of the one-slot line precedes 0.5 × 0.5 + 0.125 =
0.375. Swapping the first two instead yields (0.5 + 0.125) × 0.5 =
0.3125. Silence turns into a steady offset once the delay fills. A
drain policy that waits for this graph to become silent could run
forever.

For the repair, put gain in the left field and offset in the right
one. The expected results are +⅜, +⅛ and −⅛. The silent input alone
distinguishes the original ordering. It would fail to detect the
quarter-gain mistake because any gain times zero is zero.

## II.03 · Eight stereo frames

Only four slots are nonzero. The left path delivers +¼ at frame 2 and
+1/16 at 6. The right delivers −¼ at 3 and +¾ at 7. Stopping after
frame 5 loses the latter tag in each channel. Applying the gain to
both would change the right events to −⅛ and +⅜. Put an explicit
alignment choice on the parallel composition so a session retains the
decision even if a renderer can optimize away some delay storage.

## II.04 · A delayed identity

The first seven outputs are [0, 0, 0, ½, −¼, ⅛, −¾]. Draining three
more yields [0, 0, ¼]. Resetting between the first three inputs and
the fourth would suppress +½ at frame 3. A four-frame chunk limit
without accumulation changes internal call lengths across a cut at
two. It never creates three leading silence frames by itself.

## II.05 · Isolate the right plane

Interleaved input gives L = [½, 0, ⅛] and R = [0, −¼, ¾]. If the
same six values had arrived in planar order, they would describe
L = [½, 0, 0] and R = [−¼, ⅛, ¾]. Reversing a mistaken swap during
conversion back could conceal both errors. Check the intermediate
values against the first pair of lists.

After validating the count, fill only the suffix beginning at the
midpoint. Clearing the whole block passes a right-channel silence
check while destroying the left tags. Starting one slot too late leaves
−¼ on the right in the two-frame test and +⅛ in the single frame.

## II.06 · Compare two ratios

The two nonzero midpoints are +¼. Cubing and weighting each by ¼
gives 1/256. The center output combines both terms with ½ × (½)³,
so the trace is [1, 18, 1, 0]/256 FS. Reset restores the same trace
even after −¼. Negating the impulse reverses all three nonzero signs.

The direct peaks in FS are 0.03125 folded and 0.09375 wanted. For
the two-rate path the measured peaks round to 0.0138728 and 0.0692791.
The folded component drops from one third to about one fifth of
the wanted component. The fundamental loses more than a quarter
of its amplitude. Choose the acceptable passband ripple and folded
energy first, then design and measure a filter that meets both.

A separate way to predict the two-rate result is to evaluate each
input and each adjacent midpoint in one 16-frame period, cube those
32 values, and average neighboring cubic terms with weights ¼, ½, ¼
around each original sample. Use the periodic continuation across
the boundary and allow for one host frame of delay. Reset discards
both stored terms.

## II.07 · Carry the right type

The second duplicate expects a scalar. Its input must equal the
first duplicate's stereo output, which gives E0271 at the second
operand. Use `Left` there. Duplicating then taking the left value
returns the original mono signal. Taking the left of a stereo input
and duplicating it replaces any distinct right value.

## II.08 · Scratch and history

The fixture accepts `process` but rejects the `stage` argument to
`render` with E0277. The earlier reborrow ends at the first call.
Supplying `&mut gain` to the second lets the compiler infer the sized
type `Gain` and still use the same object.

The failed 17-frame request produces no slice. The next successful
call starts [½, −¼, 0]. If the failed request had already fed zeros
through the line, it would have displaced both tags. On the tested
target the workspace occupies 64 bytes with alignment 4. The same
start address is reused. That observation says nothing about a
different allocation inside a stage.

## II.09 · Returning an owner

The worker gets an initial zero back when it writes −¼. It returns
the owner with the two tags in order. Zeros then yield +½ and −¼.
If it started from a fresh line with just −¼, the caller would get
0 and −¼. The guard in the failure fixture borrows a `Cell`. Sharing
that counter between threads is forbidden, so transferring this guard
fails with E0277. Longer lifetime cannot supply synchronization.
An owned `Cell<u32>` is `Send` and fails the separate `Sync` check.
A plain `u32` satisfies both, so using it alone as a transfer control
would miss a mistaken sharing bound.

## II.10 · Events with the same timestamp

The fifth push fails because all four slots are occupied. Frame zero
leaves the future head in place. Frame 1 consumes 2/8 and 5/8. The
budget ends there. At frame 2 the queued 7/8 is late. It must not
change the current gain. The future head for 3 remains queued.
The next accepted settings are unity at 3 and mute at 4.

For `mix`, call `before` with the current frame, then multiply. With
settings 2/8 at 0 and 4/8 at 2 the outputs are [⅛, ⅛, ¼]. Reading
ahead by one frame would discard the initial event as late.

## II.11 · A latched stop

The time available per buffer falls from about 1.333 ms to 0.667 ms.
At 64 frames the fixed service limit allows at most 128 head
inspections. There is still processing and other housekeeping to pay
for. The second mock delivery clears the entire backing array. The
third stays silent until the owner prepares a new stream.

For the repair, use `mode.matches()`. Accepting channel count and
length without testing rate admits 44.1 kHz. Even a correct request
does not prove a physical route or actual callback period.

## II.12 · Lanes and timing

For 65 elements there are eight groups of eight and one scalar.
The first forbidden write would land at index 65. The test leaves
a recognizable value there. The denominator for 64 frames is 16,384
samples per timed batch. For 4,096 frames it is 1,048,576. A larger
batch can amortize call overhead while both data sets may remain
cache resident. Neither access pattern captures the cost of moving
through an entire production graph.

## II.13 · A link without a board

The host tree selects default and host. With defaults disabled the
minimal tree is the package alone, with no selected features.
The last response is +¼. Our custom panic handler conflicts with the
one supplied by the deliberately linked standard library. An executable
without that handler could accept the dependency. Check the dependency
graph and final image independently. An unused dependency can vanish
from the linked image. It still adds a node to the Cargo graph.

## II.14 · Change the implementation

Compiling the declaration can succeed. Linking fails before execution
until the archive is supplied. The restored implementation returns
[−⅛, ¼]. Relinking against the quarter gain produces [−1/16, ⅛].
A Cargo integration would need `rerun-if-changed` for both native
inputs and the appropriate `rustc-link-search` and `rustc-link-lib`
directives. These handle build dependencies and linker inputs. Dynamic
dependency resolution at launch remains a separate concern.

## II.15 · Discriminate the native path

A should produce [0, 0, ¼], B [0, 0, −⅛]. Reset after excitation
discards both histories. A quarter gain changes A at frame 2 to ⅛.
A missing archive must stop the link. The unrelated assertion ensures
the harness cannot count an arbitrary panic as detection of a native
gain error. Relay alone could satisfy the numerical check without
ever entering Catenae.

## II.16 · Cleanup after failure

The bad length and nonfinite value each yield two silent samples.
The successful copy returns [0, ¼]. The late fault silences both
written samples, then every further call fails and clears the output.
Destruction count stays zero until scope exit and becomes one there.
A worker that released an owner before the final in-flight use could
invalidate a live borrow regardless of how accurately it counted drops.

## II.17 · Two histories

A returns 0 and then +¼ after excitation. B returns silence after
its reset. Clearing only the first slot leaves a +¼ response at the
second tick. With one mistaken shared owner, A's first zero after B's
write would already emit +¼. The mistake advanced A's clock while
processing B. Identical inputs can conceal cross-routing or a mistaken
read from a peer at the same position.

## II.18 · Interpret the recipe

The delay emits its first tag at frame 8. Multiplication by −3/8
changes −½ to +3/16. A zero gain suppresses every tag. Reject all
three proposed invalid recipes, even though the generic delay alone
can implement a zero-frame wire. The runtime vocabulary has its own
contract. Seventeen gain choices times eight lengths gives 136 pairs.

## II.19 · An error smaller than a sample tolerance

The fused result has magnitude about 1.49 × 10⁻⁸, inside the II.06
tolerance. The separate-operation result has the bit pattern of
positive zero. Halving the smallest normal yields 2⁻¹²⁷. It has no
implicit leading one in binary32. The spectral measurement involves
rounded trigonometric values and many additions. A dyadic impulse
observed through a short power-of-two gain chain needs neither.

## II.20 · Two more frames

The four-frame handoff is [0, 0, ¼, −⅛]. An impulse at zero with a
cut at one reveals a clear on the second call. The line would lose
the only nonzero input before it could emerge.

Keep the same plan alive and remove the reset between calls. Processing
just the musical prefix of the second slice would discard the last two
tags. For the first grading example the complete output is
[0, 0, ¼, 0, −⅛, 1/16]. A PCM count of −3 scales to −1.5 and rounds
to −2 here. Signed integer division by two would truncate toward zero
and yield −1.
