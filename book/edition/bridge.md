# A four-frame listening test

Put a positive sample next to a smaller negative one, then append two
zeros. The values are +½, −¼, 0 and 0 in full-scale units. Send them
through a gain of ½ followed by a two-frame delay. The new gain
parameter is a signed integer measured in eighths. Write the expression
as `(gain(4)|delay(2))`. Read from left to right. A delay of two
means two complete frames of silence on startup.

| Input frame | Input | After gain | Output | Ring after writing, oldest first |
|---|---:|---:|---:|---|
| 0 | +½ | +¼ | 0 | 0, +¼ |
| 1 | −¼ | −⅛ | 0 | +¼, −⅛ |
| 2 | 0 | 0 | +¼ | −⅛, 0 |
| 3 | 0 | 0 | −⅛ | 0, 0 |

Ask a colleague to cover the output column. Which input will first
identify a polarity error? Which output will expose a delay line that
reads a slot just after overwriting it? Try the same test in two calls,
split after frame 0. A reset on the second call loses +¼. A continuous
stream still produces it at frame 2.

## What agreement can hide

Now move the gain behind the delay. At a fixed value, these four
outputs still agree. At the end of frame 1 the memories differ. The
original stores +¼ and −⅛. The reversed order stores +½ and −¼.
Change the gain to unity immediately before frame 2. Predict both
results before reading on.

The original emits +¼, already scaled when the input arrived. The
reversed chain emits +½. A compiler that commutes a static multiply
with a delay must reconsider that rewrite when modulation, migration
or access to intermediate state becomes observable. The output alone
never told us **where** the parameter took effect.

## Follow that difference

Volume II will turn the trace into an ownership question. Volume III
will let you move the two stages and watch the result. Volume IV will
translate their order into operations on separate storage. Return to
this table when two programs sound the same. Look for a change that
forces their histories to disagree.
