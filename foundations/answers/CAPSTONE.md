# Worked answers · I.26

Attempt [Tasks Y and Z](../CAPSTONE.md) first. The score and the
[output helper](../harbor/output.rs) stay the same for Task Y.

## Y · One delayed return

The second melody event moves from step 2 to step 3 in the next bar.
Only one melody event occupies any one frame. The intervals are
half-open, so the shared end and start index belongs to the later note.

An impulse of 0.5 gives 0.125 at the filter output, then 0.09375 on
silence. At delay length D the line returns those values one after
the other. [The corrected mix](harbor.rs) multiplies each by 0.375
before addition. Expect 0.046875 at D and 0.03515625 at D + 1. The
residual from the direct path is too small to change either binary32
result. Check for near silence at 2D. Feeding the mix back into the
line would give an unwanted second echo.

The second test puts −0.25 immediately before the bar line. The filter
produces −0.0625, then −0.046875 across the boundary. The delayed
contribution at the original index plus D is −0.0234375. Starting
a new delay per bar loses it. The starter mutes it, while a gain of
one half makes it too strong. Both changes fail the same tests.

## Z · A different last note

In the last row of [the score](../harbor/score.rs), change the last
74 to 69. In the [finished binary](harbor.rs) change the destination
to `out/variation.wav`. Leave the penultimate 69 where it is. The
last two notes now repeat A4 with distinct attacks.

Seven bars and ten sixteenth notes give 7 × 115,200 + 10 × 7,200 =
878,400. Both attacks start at zero. At the next sample, the two
continuous levels still round to the same count. Compare the files
from the onset using the verifier's fixed PCM convention.

| Frame | D5 ending | A4 ending |
|---|---:|---:|
| 878,400 | 4,244 | 4,244 |
| 878,401 | 4,407 | 4,407 |
| 878,402 | 4,571 | 4,570 |

The attack contributes zero initially, but other voices and their
history are audible. Both files have the same absolute peak at an
earlier point. An unchanged score or B4 in place of A4 fails the
[comparison](../harbor_check.py).

The bus vector owns the mixed samples. Each note borrows a subrange,
then releases it. The filter and delay keep state through the entire
mutable traversal, ending before the writer borrows the result. File
creation, buffering, allocation, waiting on writes and cleanup stay
outside any future real-time processing path.
