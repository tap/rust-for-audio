# Where does the history live?

Continue [I.17–20](STAGES.md) in the same Bash session in `$LAB/tone`.
Keep `$PACKET`, the helpers, manifest, lockfile and WAV files. Save your
edits before each copy and choose unused filenames for text captures.
The signals below are finite mono samples in full-scale units (FS).
Each probe runs offline. There is no device or playback.

Predict each error before checking. Compare the marked uses and read
the explanation. After **every edit**, check the binary again before
running. Stop on unexpected errors.

```bash
cargo +1.88.0 check --locked --offline --bin tone
```

## I.21 · Which sample leaves the ring?

A mono impulse of +0.5 FS arrives at frame zero. Put an initially
silent two-frame delay in the path. Which output frame should carry
the impulse? At 48,000 frames/s this delay is about 41.7 microseconds.
The code counts frames regardless of sample rate.

In [length.rs](length.rs), `const N: usize` introduces a **const
generic**. The caller supplies an unsigned integer known at compile
time. Think of a C++ constant template parameter setting the size of
an inline array. In Rust the impl repeats the parameter declaration
before the type it implements. Read `impl<const N: usize> Delay<N>`
as implementing the following methods for each such length.

- `cells: [f32; N]` stores exactly N samples inside each instance.
  `[0.0; N]` initializes them all to zero. No separate allocation
  holds the samples. Where the instance lives depends on its owner.
- `Delay<2>` in a type and `Delay::<2>` in an expression choose
  the same length. The extra `::` distinguishes generic arguments
  from a comparison. `new` returns `Self`, the chosen delay type.
  A length read from a file could size a vector but cannot play
  the role of this compile-time argument.
- These lengths distinguish types even if the methods have the
  same names. Find the disagreement on the line declaring `line`.

```bash
cp "$PACKET/length.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0308
```

Keep the declared type and repair the constructor call. Compare
[delay.rs](delay.rs). The type alone does not require N to be
positive. Define a zero-frame delay as a wire. Returning the input
early avoids both indexing an empty array and taking a remainder
with a zero divisor.

For positive N, `next` names the slot to replace. Advancing it by
one and taking the remainder modulo N wraps the index back to zero.
The starter writes, advances, then reads. Trace the indices on paper
before running. What happens with a single slot?

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task A.** Change only `tick`. Preserve the zero-frame wire. For
every other length, return silence for the first N calls and then
the input from exactly N calls earlier. Keep one ring with independent
history per delay. Predict what two silent inputs would flush after
the two-frame line receives −0.5 followed by +0.25.

```bash
cargo +1.88.0 run --locked --offline --bin tone > delay.txt &&
    python3 "$PACKET/verify.py" delay < delay.txt
```

## I.22 · Can the user reorder the stages?

In [concrete.rs](concrete.rs) compare two racks. Both take one
sample through an ordered sequence of stages with the I.18 `tick`
contract. Each stage accepts and returns one sample immediately.
Our gains are linear multipliers. `Clip` uses `clamp` to restrict the
sample to the interval from the negative limit to the positive limit.
The supplied limit is positive and finite.

In `fixed`, one type parameter `S` describes every stage in the
borrowed slice. The call on the gain array selects `Gain` for `S`.
This is **static dispatch**. We know which implementation to call
from the concrete type, even when the slice length varies at run time.

Suppose the next slot can instead hold either a clipper or a gain.
Both implement `Stage`, yet neither type converts into the other.

- `Box::new` moves our nonzero-sized value into a heap allocation.
  `Box<T>` owns the value exclusively, like a C++ unique owner.
  Dropping the box drops the value and releases its storage.
- A **trait object**, `dyn Stage`, hides the concrete type while
  retaining its stage interface. Its size can vary, so use it behind
  a pointer. At a binding expecting `Box<dyn Stage>`, Rust can
  coerce a box of a suitable concrete implementer to that type.
  A vector of these boxes has one element type throughout.
- A pointer to this trait object carries a data pointer and method
  table metadata. Calling `tick` through it selects an implementation
  at run time, **dynamic dispatch**. Method lookup can dereference
  the box and borrow the stage mutably. Compare a C++ virtual call,
  without assuming a shared layout, ABI or any particular timing.
- The trait must be **dyn compatible**. Here `tick` takes
  `&mut self` and has a fixed argument and result type. A method
  with a type parameter cannot be dispatched through that table.
  A trait may exclude such a method from object use with a
  `where Self: Sized` bound. `Sized` means the implementing type's
  size is known at compile time. Requiring it on the whole trait
  would preclude this trait object.

Which box type does the binding for `clip` require?

```bash
cp "$PACKET/concrete.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0308
```

Change only the binding's type to accept either implementation.
Compare [rack.rs](rack.rs). The starter visits only the first box.
`rack.reverse()` reverses the order of the existing boxes in place.
Predict all three readings.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task V.** Change only `route`, including parameter mutability
if needed. Visit every stage exactly once per sample in the given
order, passing each output to the next stage. Preserve the original
instances and their histories across calls. Return the input unchanged
for an empty rack. Check why the two stage orders differ at +0.5 FS.
Would an input of +0.0625 distinguish them?

```bash
cargo +1.88.0 run --locked --offline --bin tone > rack.txt &&
    python3 "$PACKET/verify.py" rack < rack.txt
```

## I.23 · Can the display and the gain knob disagree?

In [moved_knob.rs](moved_knob.rs) the editor and meter need handles
to the **same** control. `Rc` is a single-threaded reference-counted
owner. `Rc::new` moves the value into shared storage. Moving the
handle leaves the old binding unusable. Calling `Rc::clone` with
a shared reference to a handle creates another strong owner of the
same allocation. The final strong owner drops the value.

Compare the sample source. `Arc` uses atomic reference counting,
closer to the ownership bookkeeping of a C++ shared pointer.
`Arc::clone` also shares one allocation. Here `source` and `playback`
read the same immutable array through automatic dereferencing.
Which earlier move prevents this program from compiling?

```bash
cp "$PACKET/moved_knob.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0382
```

Keep both owning handles by cloning the knob handle for the meter.
Compare [shared.rs](shared.rs). Ordinary shared access rules out
direct mutation. The control uses **interior mutability**, types
that allow specific updates through shared references.

- `Cell<f32>` lets `gain.get()` copy out the float and `gain.set`
  replace it without handing out a reference to the stored sample.
- `RefCell<Vec<f32>>` checks borrows at run time. `borrow()`
  returns a guard permitting shared access. The guard holds that
  borrow until dropped. `try_borrow_mut()` returns a result. The
  `Ok(mut log)` pattern binds the exclusive guard on success.
  `log.push(value)` appends through the guard and may grow the vector.
  A conflicting borrow leads to `Err`, handled by the `else` branch.
  Using `borrow_mut()` instead would panic on that conflict.
- While `view` lives, it protects the history alone. Does it
  prevent writing the gain? The inner block ends before the second
  edit, releasing the guard. The next edit requests a **different**
  value. Predict the two statuses, both displayed gains, the history
  on each attempt and the two scaled samples.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task K.** Change only `Control::set`. On a history borrow conflict,
return false and leave **both** fields unchanged. On success append
the requested value once, even for a repeated value, set the gain
to that value and return true. Keep both attempts and the held
guard. What would happen if the meter held an exclusive guard instead?

```bash
cargo +1.88.0 run --locked --offline --bin tone > shared.txt &&
    python3 "$PACKET/verify.py" shared < shared.txt
```

This rule covers borrow conflicts in one thread. `Send` marks types
safe to transfer across threads and `Sync` marks those safe to share
by reference. `Rc` offers neither. Replacing it with `Arc` does not
make this control safe to share across threads. Both cells lack
`Sync`. Even for suitable data, count updates cost work and a final
drop can destroy values and free memory. Keep these experiments
offline. Volume II revisits ownership at the audio boundary.

The terminal checks compare the printed traces. Explain your state
changes and compare the [worked answers](answers/EFFECTS.md).
Save the corrected line for [I.24–25](LIBRARY.md). Which parts of
that delay should callers be allowed to change directly?

[Const parameters](https://doc.rust-lang.org/1.88.0/reference/items/generics.html#const-generics)
· [Trait objects](https://doc.rust-lang.org/1.88.0/reference/types/trait-object.html)
· [Dyn compatibility](https://doc.rust-lang.org/1.88.0/reference/items/traits.html#dyn-compatibility)
· [Box](https://doc.rust-lang.org/1.88.0/std/boxed/)
· [Rc](https://doc.rust-lang.org/1.88.0/std/rc/)
· [Arc](https://doc.rust-lang.org/1.88.0/std/sync/struct.Arc.html)
· [Cell types](https://doc.rust-lang.org/1.88.0/std/cell/)
