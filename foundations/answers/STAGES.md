# I.17–20 · Worked answers

Attempt the [four tasks](../STAGES.md) first. Explain each trace and
compare the method. Some different programs produce identical samples.

## M · Drive the lazy adapter

[Meter answer](meter.rs). Calling `into_iter` on the vector consumes
it. Save the count first. The earlier inversion only borrows it.
The starter's unused adapter gets zero requests. Collect that adapter's
results into `inverse` and remove the separate inversion. There are
now two visits before the first meter reading. Pairing each sample
with its negative and scaling their sum by ½ produces two zeros.

The symmetric pair has absolute peak and RMS of 0.5 FS. Mean
magnitude also gives 0.5 FS. For −0.5 and 0.25, peak stays 0.5,
while mean magnitude falls to 0.375. An explicit sum-of-squares loop
would accumulate ¼ then 5/16. Divide by two and take the square root
to get about 0.395285 FS. In the DC example the mean is 0.375.
The shared sum has finished when the exclusive iterator subtracts
that value, leaving 0.125 and −0.125 FS.

## C · Clear one instance

[Stage answer](stage.rs). Implement the required gain method first.
Its default clear leaves the multiplier at 0.5. Gain produces
[0.5, 0, 0]. Each pole starts at zero. A's first input produces
0.125. B still responds to silence with zero. For A's next two
silent frames multiply the previous state by ¾, giving 0.09375
and 0.0703125. B reaches the same values in one block.

The default clear leaves both poles ready to emit 0.052734375
on silence. Set the receiving pole's state to zero in its override.
Only A's result changes, to zero. Repeating the clear changes nothing.

## H · Keep the order and the history

[Runner answer](runner.rs). The bound lets the compiler check
`stage.tick` even before it knows which stage the caller will supply.
The starter uses gain twice, giving [0.25, 0, 0]. The pole stays at zero.

Run the first stage on the full block and feed its edited block
to the second. Gain then pole gives the I.18 output, with 0.0703125
in the pole. Pole then gain gives the same output here. From rest
the linear filter scales with its input, and these short computations
are exact in binary32. In reverse order the pole stores **0.140625**.
A following change of gain can reveal the mismatch. To check the
order directly, label stage calls 1 and 2. For two frames within
one block expect 1, 1, 2, 2. Interleaving the stages can give the
same samples while violating that schedule.

## D · Decide from either polarity

[Port answer](port.rs). The shared iterator supplies `&f32`, while
`Level` requires `f32`. Passing the vector moves it into `route`,
where consuming iteration yields owned floats. The first port maps
them to [0.5, 0.25, 0.125]. The starter treats equality as over,
giving [true, true, false]. Compare the absolute value strictly
against the threshold for [true, false, false].

Passing levels alone would also accept a signed comparison with
strict inequality. Direct signed input exposes the difference.
At 0.375 FS the negative and positive half-scale values both exceed
the threshold in magnitude. Exactly −0.375 FS gives false. Which
constraint would fail if you fed these Boolean decisions to `Level`?
