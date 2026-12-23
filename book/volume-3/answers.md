# Fold · Worked answers

Attempt each numbered task before opening its entry. The matching
function in [check.cjs](check.cjs) checks the named behavior from
the same source as the editor. Explain the prediction as well as
the observed output. The browser exercises are separate.

## III.01 · Entry

Gain gives ¼, −⅛, 0 and 0. The two-frame line gives 0, 0, ¼ and
−⅛. At length three only the first positive tag reaches the end
during the observation. The fifth input, zero, lets the line emit
−0.125 FS at frame 4. The full trace is `[0,0,0,0.25,-0.125]`.
A missing outer group leaves the parser staring at the bar after
the first complete stage. Node can run these cases without loading
HTML, a webview or an audio driver. On desktop the three replies
give **Desktop · matched**, **Desktop · incompatible** and
**Desktop · denied** respectively.

## III.02 · Tuning

| Request | Enters model | Revision after reply | Reason |
|---|---|---|---|
| Other caller, 500 Hz | No | 1 | Different object |
| 19 Hz | Yes | 1 | Below the frequency limit |
| Open | No | 1 | Unknown operation |
| 500 Hz | Yes | 2 | Valid current request |
| Level 4 | Yes | 2 | Still expects revision 1 |

The last request targets an older snapshot, even though the newer
change affected frequency alone. In the browser 375 Hz gives
128 frames per cycle. Expect revisions 2, 2 and 3 after the three
submissions. The successful changes trigger fresh local renders.

## III.03 · Levels

Submitting `["level",4,1]` gives revision 2. Before submission the
peak stays at ⅛ FS. It rises to ¼ FS on acceptance.

In the ramp the starting value is ¼. Each step adds 1/16. On a +½ input the
outputs are 5/32, 6/32, 7/32 and 8/32. Starting at index zero
without adding one would repeat ¼ and stop at 7/16 gain. After
two steps the current gain is ⅜. It seeds the new ramp regardless
of the old target displayed by the UI.

## III.04 · Columns

The boundaries are 0, 2 and 5. The first column ranges from
0 to +½, the second from −¼ to 0. Moving the positive tag to
index two leaves a silent first column and widens the second
to [−¼, +½]. A first-sample display misses the original impulse.
A canvas clips geometry to its rectangle. Detect and label an
overrange numerically before plotting.

## III.05 · Spectrum

A periodic Hann produces peak readings ⅛, ¼ and ⅛ at bins 15,
16 and 17 for the test tone. Fold's initial gain output has half
those values. Bin spacing is 46.875 Hz. At 770 Hz the nearest
bin is still 16, so the label can read 750 Hz. Painting twice
as often cannot change that spacing. A delayed measurement still
describes the earlier acquisition.

## III.06 · Response

At 6 kHz one frame represents π/4 radians. Two delayed frames
give −π/2. The ideal pole response is one at DC and 1/7 at
Nyquist for a = ¼. Rounding recursive state and summing a finite
response perturb the analytical result. The endpoint test allows
an absolute 2 × 10⁻⁷ difference in gain. Zero gain leaves no
complex angle to report.

## III.07 · Transport

No transport operation is authorized. The revision stays at one.
Tuning needs a separately prepared, permitted and confirmed output
path to produce sound. Recording needs a start confirmation after
input and destination authorization and an end confirmation after
quiescence, pending writes and finalization. Account for gaps.
Mono PCM16 occupies 48,000 × 2 = 96,000 bytes before the header.

## III.08 · Migration

The canonical result is `F2;R1;750;2;5;gain(4)`. The missing
level became two eighths. ID 5 survived. An unrecognized registry
prevents loading. A gain has no sample history, but a saved pole
would likewise start at zero. Delay contents, pending edits and
undo stacks stay outside this format. At ID 999999 the import
fails without a commit. Loading the record with ID 6 resets
the allocator and the next import receives 7.

## III.09 · Identity

The ordered IDs following a swap change from 1,2,3 to 1,3,2
in a model created directly from the identical pair. Imported
text uses later numbers. The grouped text remains unchanged.
A duplicate-ID session fails even though two identical gains
would still compute a quarter-scale output. Check identity using
the saved session bytes.

## III.10 · Palette

Connect produces `(gain(8)|delay(2))`. The original gain keeps
its ID. At the root the delayed output starts silent. An appended
default pole would start at ⅛ FS on a +½ impulse. A caller need
not use the menu. An own-property check excludes prototype
members that happen to be valid JavaScript property names.

## III.11 · Connect

A proposed stereo output cannot feed the mono delay. The error
leaves the revision and last render intact. Focus returns to the
gain. Duplicating the whole path instead supplies a complete path
per lane. After a sibling exchange, compare ordered session IDs
and the rendered grouped score for keyboard and pointer gestures.
An undo removing a selected nested leaf returns focus to its
closest surviving parent or ancestor.

## III.12 · Nesting

Pairing the whole initial path retains the original three IDs on
the left. Three more go to the right and one to the new root.
Pairing this stereo output would give 15 nodes, still below 31,
but the lanes now violate the mono input requirement. Sharing
a delay line would feed one channel's history to the other.

## III.13 · Association

Swapping the first root produces `(gain(-8)|(gain(4)|delay(2)))`.
The second gives `((delay(2)|gain(-8))|gain(4))`. The first
primitive is now the inverter in one case and the delay in the
other. Compare the impulse arriving at Delay In. Its amplitude
is −¼ in the first and +½ in the second. The final amplitudes
can agree despite different state.

## III.14 · Routing

Both first outputs are +¼. The second pair gives +1/16 and −½.
Swapping gains gives a gain of −1 on the left and ½ on the right.
Both lane signs reverse for nonzero inputs. A partial input
frame must fail before any state update or future calls could
see histories from different host times.

## III.15 · Contracts

Use `parallel<(gain(4)|delay(2)),delay(2)>`. Each lane first
responds at frame two to simultaneous impulses. With staggered
tags both outputs start silent for two frames. The left emits
+¼ alone at frame two and the right emits −¼ alone at frame
three. If both cursors used the same slot, the right could read
the left's newly stored tag in frame zero.

A block wrapper lies outside the grammar,
so parsing rejects it. A pair of different valid delays can
parse and then fail composition. Removing a wrapper silently
could change output counts, startup delay and partitioning.

## III.16 · Rollback

The failed three-frame edit leaves both children at two and
preserves the revision. Cancel resets the inspector. Loading
the same session advances the revision without changing its bytes. Import `parallel<delay(3),delay(3)>`
for a valid atomic change. A command still pointing to the prior
revision fails before mutation, regardless of whether a numeric
ID happens to remain present.

## III.17 · Language

The closing parenthesis in `(gain(4)|)` occupies offset nine.
A second stage must start there. Restoring `delay(2)` before
the close repairs the score. Omitting the outer grouping leaves
an unexpected suffix. Starting from one leaf, seven serial
appends produce depth eight and 15 nodes. Append number eight
exceeds depth long before the node limit.

## III.18 · Isolation

The first line emits +½ after the extra silent input. The
second emits zero. Replacing 1.01 FS with zero increments the
first plan's counter once. Its next output stays zero. For
each gain and delay, the sample at i is zero during startup,
then input at i minus the delay times Q/8. Seventeen gains
times eight delays give 136 combinations.

Only the fresh plan made at −4 eighths inverts the tag. The old
probe still reports +¼ at Out. Each original pole emits ⅛ and
then multiplies that history by ¾ for each zero input. The short
frame fails before either line advances, preserving +¼ and +½.

## III.19 · History

Revisions 1, 2, 3 and 4 correspond to original, edit, undo
and redo. Undo followed by a new edit abandons the redo branch.
Eight undos following nine edits reach the first edit. A ninth
would require a discarded snapshot. In the second test the pair
used IDs 999998 and 999999. Undo keeps those numbers reserved.
All three failed attempts preserve both stacks. Old stream history describes
a different frame position and does not belong to this undo.

## III.20 · Publication

A is token one. B and C are two and three. A survives both
the stale success and the failure. D becomes active with token
four at installation. Any control for A now fails, as does
sequence one for D after sequence two. Without A and before
D the correct output status is stopped.

## III.21 · Catalog

Gain ranges from −8 to 8, default 4. Pole ranges from 1 to 8,
default 2. A step in either is ⅛ of a dimensionless multiplier.
Delay spans 1 to 8 frames, default 2. A test iterating only over
remaining entries would skip a deleted one. The fixed four-frame
entry test explicitly depends on gain.

## III.22 · Inspector

With no valid commit the accepted graph and plot remain unchanged.
Cancel restores the prior integer. Negative eight gives −1 gain.
The impulse sign and phase distinguish it from positive unity.
A future slider could quantize to integer steps for convenience.
The model must still reject fractional, mistyped or excessive
requests independently.

## III.23 · State

Duplicating the chain gives stereo, eight state floats and four
leaf visits. Explicit delay stays three frames. With a = ½ a
+½ impulse yields +¼, +⅛ and +1/16. A byte budget must also
cover indices, alignment, configuration, object layout, scratch,
buffers and any simultaneous replacement path.

## III.24 · Telemetry

The outstanding A reply must be acknowledged and discarded. Only
the latest B frame survives the intervening pushes. In the test
its counter is 200. Age 100 ms passes and 101 ms fails. A port
change also invalidates an earlier reply. Returning to Out creates
another subscription. Rewriting the consumer's copy cannot alter
the private identity or acquisition time. During a fade identify
individual generation traces separately. A mixed trace needs
both identities and the transition interval.

## III.25 · Probes

Delay In receives +¼ at frame zero and Out emits +¼ at frame
two. The ratio across that joint has unit magnitude and phase
−π/2 at 6 kHz. Swapping the stages changes the Delay In tag
to +½. The final plot cannot locate the gain. The internal probe
can.

## III.26 · Accounting

Left visits two leaves and right one per frame. At 48 kHz that
is 96,000 plus 48,000 per second. Two two-frame lines occupy
16 sample bytes. Two eight-frame lines require 64 sample bytes.
Explicit latency rises to eight frames. Visits stay constant.
Inspect whether the implementation shifts every sample of the
line on each call.

## III.27 · Permission

A legal score reaches the export policy and is denied. An
extra statement fails parsing earlier. For an unequal pair
send a left tag at zero and a different right tag at one with
a two-frame delay on the right. Fold should reject that pair.
An aligning implementation would delay the left tag to frame
two as well as emitting the right tag at three. Silence cannot
expose these offsets.

## III.28 · Generated stage

The first two frames give zero. The delayed −¼ produces a
pole output of −⅛. Next the delayed +⅛ cancels that history,
leaving zero. Rust export checks the channel contract before
creating any source. The second fixture assigns ID 1 to the group,
then fields `s2` and `s3` to its delays. The +½ tag appears at
frame three. A duplicate ID would give two fields the same Rust
name. The exporter refuses this case. An optimization preserving these four
numbers must also preserve continuation, including the correct
pending values of every stateful stage.

## III.29 · Bounce

Input frames 528 and 560 have phases ¼ and ¾ of a cycle
modulo whole cycles. Both are beyond the attack and before
release. The resulting levels ±⅛ give counts +4,096 and
−4,096 after the delay. Read signed little-endian values at
byte offsets 1,104 and 1,168. One mono second occupies 96,044
bytes including the header.

## III.30 · Reopen

The session retains 375 Hz. The rejected frequency and malformed
score make no commits. The stereo example places the gain
branch first, the pole branch second, both with two explicit
delay frames. Text import mints new IDs. Swap followed by undo
returns the saved session bytes at a later revision. Loading
that session resets history, and the stereo file has 192,044
bytes. Check the selected right lane separately from the root's
first-channel plot. The last mono command returns 0, 0, ¼ and
−⅛ before any compiler is needed.
