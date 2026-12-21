# Worked answers · I.05–08

Compare your source, predictions and reasoning after attempting the
[tasks](../FRAMES.md). A matching number alone leaves the method open.

**U · [units.rs](units.rs).** The dry amplitude is ¼ FS, or 8,192 counts.
The wet amplitude is ¼ of that, or 2,048 counts. Both fit the signed
16-bit range −32,768 through 32,767. The separate integer probe accepts
32,767. At 32,768 the checked conversion fails. The cast keeps a high
sign bit followed by fifteen zeros, giving −32,768. Note 69 sets the
exponent to zero, so A4 is 440 Hz. For 81 the exponent is one, giving
880 Hz. Keep the offset at 69 when changing the input.

**W · [shape.rs](shape.rs).** Both terms change sign when the input
changes sign. At +½, the linear term is ¼ and the cubic term is ⅛,
so the difference is ⅛. At −½ it is −⅛. Removing the trailing semicolon
restores the expression as the value of the function body. A declared
return type cannot supply a missing result.

**T · [render.rs](render.rs).** At 48,000 frames/s with four frames per
cycle the frequency is 12,000 Hz. The 480 frames span 10 ms. The raw
signed 16-bit cycle is 0, 4,096, 0, −4,096. At 960 frames and 0.0625
gain the duration is 20 ms and each of the 240 cycles is 0, 2,048, 0,
−2,048. Only the last sample changes under this gate because the first
already equals zero. Check that the gate also handles a nonzero first
sample by reading the condition. A missing directory prevents file
creation before the first frame is written. An existing file also causes
a failure because the helper protects previous work.

**B · [buffer.rs](buffer.rs).** After four pushes the valid indices
are 0 through 3. A fifth push writes the first cycle value at index 4.
The sequence in FS is 0, 0.0625, 0, −0.0625, 0. The first absolute peak
is 0.0625 at index 1. With a non-strict comparison, the equal magnitude
at index 3 would displace it. A reserved slot becomes accessible by
index only once it belongs to the vector's length. Reading index 4 with
length 4 panics even when the allocation can hold eight samples.
