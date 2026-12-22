# Which behavior belongs to the library? · Worked answers

## J · Follow both default requests

In I.15, `pcm::read` and `pcm::save` are visible to the parent.
The header builder has no `pub` and stays inside the module. Callers
can exchange counts without knowing how the header is built. In the
new workspace, a consumer can replace a `Delay` with a fresh instance,
but cannot put its cursor outside the buffer by assigning to `next`.

Inspect the [corrected root manifest](workspace.toml). Only the path
dependency changes. With the starter, a request for `tone_dsp` also
requests its defaults. Even when the selected `tone` package has no
features, the tree shows `default,peak` on the library. Deleting
`monitor` from the root defaults leaves this second request intact.

Set `default-features = false` on that dependency. Now `monitor`
forwards the peak request explicitly and `stats` adds energy.
Read the following as expected first lines in command order.

| Root selection | Starter | Corrected |
|---|---|---|
| default | `(Some(0.5), None)` | `(Some(0.5), None)` |
| none | `(Some(0.5), None)` | `(None, None)` |
| stats only | `(Some(0.5), Some(0.25))` | `(None, Some(0.25))` |
| default and stats | `(Some(0.5), Some(0.25))` | `(Some(0.5), Some(0.25))` |

The readings describe the input block. Both processors still see
the same impulse. Neither `tick` depends on a meter feature.

## X · Test the comparison as well as the processor

See [response.rs](response.rs). The starter accepts an error of
0.0001 FS at silence, a thousand times the floor. A strict equality
test rejects even 0.00000005 FS. Both fail `tolerance_contract`.

Check both operands for finiteness first. An infinite target can
otherwise give an infinite budget and let infinity compare equal to
itself. Measure error in either direction with `abs`. Scale the
allowance by the magnitude of the prediction so a large error cannot
increase its own budget. At zero, the binary32 value of `1e-7` passes
on the boundary. Its successor `1.0000001e-7` fails. At −0.5 FS the
allowance is the same as at +0.5 FS.

With the 0.4 FS test pulse, the initial pole output is approximately
0.1 FS. With zero input each update subtracts a quarter of the state,
so the next predictions are 0.075 and 0.05625 FS. The delay simply
copies the stored binary32 representation of 0.4 at frame 3.

With the 0.5 FS plot pulse, the pole starts at 0.125 FS. At frame 3
it is 0.125 × 0.75³ = 0.052734375 FS. Moving the tall square to frame
2 or 4 preserves peak and energy but fails the indexed trace check.
This is why a meter alone cannot verify latency.

[Return to I.24–25](../LIBRARY.md) · [Focused replay](LIBRARY-REPLAY.md)
