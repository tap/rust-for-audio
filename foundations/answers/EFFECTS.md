# I.21–23 · Worked answers

Try the [three tasks](../EFFECTS.md) first. For each answer, explain
which value the program reads before the next write.

## A · Return the oldest sample

The expected type is `Delay<2>`. The three-slot constructor makes
a different type. After repairing the length, the starter still
outputs the impulse one frame early. With one slot it returns the
current sample immediately.

[Delay answer](delay.rs). Save the old sample **before** replacing
it. Advance the index after writing and return the saved sample.
Starting from silence, the two-slot ring now produces these readings.

| Frame | Slot replaced | Input (FS) | Old value returned (FS) |
|---|---|---|---|
| 0 | 0 | 0.5 | 0 |
| 1 | 1 | 0 | 0 |
| 2 | 0 | 0 | 0.5 |
| 3 | 1 | 0 | 0 |

After N positive-length calls the next slot holds the first input.
Each later write also survives exactly N calls before replacement.
The wire returns −0.25 directly. Feeding −0.5 and +0.25 into a
fresh two-slot ring and then sending two zeros returns those values
on frames 2 and 3. A caller that stops too early misses this tail.

## V · Follow the boxes

Boxing the clipper as `Box<Gain>` would require a gain inside
that box. Coerce to the common `Box<dyn Stage>` instead. The fixed
pair takes 0.5 to 0.25 then 0.0625. With only the first stage active,
the dynamic rack gives 0.25 in the original order and 0.125 in reverse.
Index zero would panic for an empty rack.

[Rack answer](rack.rs). Make the local parameter `x` mutable.
Iterate over the borrowed boxes. Replace the sample with each
stage's return value. Even the last stage runs exactly once.
An empty slice leaves the input unchanged. The boxes and their state
remain with the caller.

Gain first gives 0.25, then clipping gives 0.125. Clipping first
gives 0.125, then gain gives 0.0625. At input 0.0625 neither
order reaches the limit. Both give 0.03125, so that input alone
would miss a routing mistake.

## K · Keep the last committed setting

Cloning the `Rc` handle keeps the original usable. In the starter
the meter sees 0.25 even when the first change reports false.
The gain changed before the history refused the exclusive borrow.

[Shared control answer](shared.rs). Acquire the guard first.
On failure the method never reaches either write. A held exclusive
guard would also block the update. The original gain stays 0.5 and
the empty history stays empty. After the guard drops, the second
edit appends 0.75, sets gain to 0.75 and returns true. The history
contains just that one value. Both handles read the same control.
The two immutable samples scaled by that gain give 0.375 and
−0.1875 FS.

Keep the ring index and sample array private in the upcoming module.
A public operation can advance them together without giving callers
a chance to leave an invalid index. See the [focused replay](EFFECTS-REPLAY.md)
for checks beyond the printed cases.
