# Worked answers · I.09–12

Compare with the [four tasks](../BORROWS.md) after trying the edits.
Trace the ownership of each buffer even when the output matches.

**O · [owner.rs](owner.rs).** The copied peak remains +0.0625 FS.
In [moved.rs](../moved.rs), moving the vector on line 5 leaves
the read of `audio` on line 6 without a value. Read the length of
`master`, five. Assigning a fresh one-sample vector to `audio` needs no old value. Its first sample is
zero. Cloning the master gives a second five-sample allocation. Replacing
index zero with the copied peak times ¼ gives +0.015625 FS. At ½ it
gives +0.03125 FS. The master still opens at zero. In the C++ probe
the source remains a live object after move construction. Its size can
be queried but a call to `front()` requires a nonempty vector.

**L · [borrow.rs](borrow.rs).** The shared reference created on line
14 of the failure is read on line 16. The exclusive borrow on line 15
would overlap it. Print first so the shared read ends before the edit.
The short reborrow ends when the helper returns. After `edit.len()`
the caller reads its vector directly. At ¼ gain, the two frames are
+0.125 and −0.0625 FS. At ½, they are +0.25 and −0.125 FS.
A gain of −½ reverses both signs. Editing a clone would leave +0.5
and −0.25 in the original. Replacing the original with that edited
clone would print the right samples but change their address. Both
allocations were live when the clone was made. Length zero skips
the loop entirely.

**P · [planes.rs](planes.rs).** Interleaving gives [0.5, −0.25,
0.25, −0.5]. Splitting there at two would separate the first frame
from the second. In planar order [0.5, 0.25, −0.25, −0.5] the same
split separates the channels. Neither returned slice reaches into the
other. The starter silences both left samples. Move the fill to the
right slice to get [0.5, 0.25, 0, 0]. Three samples leave a half frame.
The guard rejects the request before writing, preserving all four values.
Unequal lengths in either direction also fail. Two empty slices succeed.

**F · [frame.rs](frame.rs).** Borrowing local scratch on line 4 of
the failure would leave a reference to storage that goes away when
`first` returns. A lifetime name describes a relationship between
borrows. It cannot prolong that storage. Borrowing indices 0 and 1
directly from the caller fixes the problem. The cue prints [0.125,
−0.125] and goes out of scope. The first program frame [0.5, −0.25]
is still available through the result. Tying the result to the cue too
would prevent that last use. For frame two skip two samples and apply
`first` to the suffix. The result [0.25, −0.5] spans exactly one
frame even if more follow. Skipping one sample would splice the first
right value to the second left value.
