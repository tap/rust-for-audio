# Where does the next sample come from?

Start with a score. A synthesizer plays the last note of a phrase, the
players stop, and a second, quieter copy of the note trails into the gap.
What part of the program is still carrying music when the input has
already gone silent?

An audio engineer might reach for an impulse response. A C++ programmer
might inspect the lifetime of a delay line. A compiler engineer might
look for the load that must precede a store. All three investigations
can find the same mistake. We will use Rust to make the connection
visible, then build a way to draw and translate the program.

## How to read this book

**Pull request previews are untrusted.** Before running commands,
use a trusted checkout that has been independently reviewed. The
revision identifies the files. It cannot tell you whether they are safe.

Start with Volume I if Rust is new to you. You should already be
comfortable with signal processing, templates, buffers and the lifetime
of C++ objects. The first lessons open in a shell. Keep a text editor
beside it and predict the next observation before you press Return.
Some commands are meant to fail. Locate the offending use, explain
the conflict and make the smallest repair before moving on.

Each volume has its own starting files. A reader who knows the earlier
material can enter at a volume boundary. All source links identify a
specific revision. Use that revision for the whole trip. The worked
answers are at the back, so you can try an edit without seeing its
solution first. Check which object changed as well as which number
appeared. A program that edits the wrong copy can print all the right
numbers.

## Two ways to finish a lab

The common path uses local, offline examples. Run it without an audio
device. You can inspect a WAV one count at a time and exercise an
editor without installing a native compiler service. Use low monitor
gain for the finished music. Leave the diagnostic signals in files or
on paper.

Some engineering questions require an authorized C++ checkout, a desktop
runtime, a reviewed target or a physical device. In those sections,
work through the recorded experiment and the rejection case. A test
that stops a bad installation tells you something important, even when
you have no authority to run the proposed machine code. The final
chapter distinguishes the programs you can run from the work still
required for a live system.
