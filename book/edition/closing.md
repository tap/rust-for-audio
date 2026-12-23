# What happens on the next block?

A musician has just edited the second stage of a running chain. The
screen shows the new control value. Which version will produce the
next sample? By now you know why the screen alone cannot answer.

The editor can name the requested revision and show a validation
error without disturbing the accepted program. The compiler can
report that one job succeeded after a newer edit superseded it. The
engine can name the last installed generation. Only a confirmation
from the processing boundary can tell a meter which history it is
displaying. Those distinctions survive changes of language, compiler
and device.

## A final review at the workbench

Run the reference example again. Save its grouping, the first four
outputs, the initial state and the call boundaries. Change one valid
parameter, then try a malformed expression. Show the first point
where the bad input is rejected. Can you reconstruct the old program
without reparsing the rejected draft? Explain how you would detect
an accidental reset even if the first two output frames were silent.

Now inspect the [separate C++ bridge](../../tests/f02/README.md)
and the [Clang experiment](../../tests/f03/README.md). The former
has evidence for a particular offline native owner. The latter
demonstrates steps in preparing a different program. Neither recorded
result establishes that the edited graph just ran as a native kernel.
That assertion needs a trace from the accepted graph through the
bound entry to the measured output, with fallback disabled.

## When to leave the device stopped

The [target review](../../docs/audits/target/REVIEW.md) and
[device protocol](../../tests/f06/DEVICE.md) describe different ways
a correct numerical result can still fail admission. A symbol may
bind to the wrong owner. A valid old owner may die too soon. A
correct crossfade may exceed its deadline. Keep a running, admitted
program intact when a replacement fails. With no admitted program,
stay stopped and make the offline render available.

Return to the last chord of *Glass Harbor*. When you hear the delayed
notes, you can identify the samples that survived, the storage they
occupied and the work that must finish before the next block. Keep
that same account for every new stage you add.
