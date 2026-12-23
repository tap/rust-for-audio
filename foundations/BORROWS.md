# Who can edit the next frame?

Continue [I.05–08](FRAMES.md) in the same Bash session in `$LAB/tone`.
Keep `$PACKET`, the manifest, lockfile, writer and WAV files. Each
`cp` replaces the entry point. Save your working edits separately
before each copy. Use fresh names for the text captures. These offline
probes print binary32 levels in full-scale units. No playback or clock.

Before each run, predict the values or point to the first illegal use.
For an expected failure, compare the primary location in `src/main.rs`
with the other uses the compiler marks. Read the explanation, make the
smallest repair, then compare with the linked starter. After **every**
edit check the binary before running it. Stop on unexpected errors.

```bash
cargo +1.88.0 check --locked --offline --bin tone
```

## I.09 · Who owns the five samples?

The `vec!` macro builds a vector from the five values you rendered in
Task B. In [moved.rs](moved.rs), trace two reads by value.

- The element at index 1 is an `f32`. Its type supports `Copy`, so
  `copied` gets the value and the element stays available.
- The whole `Vec<f32>` owns storage. Binding it to `master` moves that
  ownership. The elements stay in place. The old binding `audio` is
  now uninitialized. Its `mut` permits a fresh assignment later.

Which length can you read before that assignment? Try this expected failure.

```bash
cp "$PACKET/moved.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0382
```

Repair the length read. Compare [owner.rs](owner.rs). The method
`clone()` uses `Clone` to make an independent copy of this vector,
allocating storage and copying the samples. Other types can implement
cloning by sharing resources. Predict the opening sample on each path.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

As in C++ RAII, cleanup follows ownership. At the end of this scope
Rust drops the initialized vectors, releasing each allocation once.
The original allocation belongs to `master`. Reassigned `audio`
owns just the reset vector. Rust calls a type's `Drop` cleanup when
present and drops its fields. We revisit fields in I.13.

**Task O.** Feed half the copied sample into **only the first element**
of the monitor clone. Keep the original master, copy and reset. Explain
why the reset succeeds even though the earlier read failed.

```bash
cargo +1.88.0 run --locked --offline --bin tone > owner.txt && python3 "$PACKET/verify.py" owner < owner.txt
```

For comparison read the [C++17 probe](../pilot/guide/move.cpp).
`std::move(a)` casts to an xvalue. Binding `auto&&` just aliases
`a`. The later construction of `b` selects the vector move constructor.
The source is valid with unspecified state. Why guard `front()` with
a size check? Optionally run the assertions with G++ in a fresh output
path. Expect silent success.

```bash
g++ -std=c++17 "$PACKET/../pilot/guide/move.cpp" -o "$LAB/move"
"$LAB/move"
```

## I.10 · Can a helper change the original?

A **borrow** gives temporary access. Read [overlap.rs](overlap.rs).

- `&audio` creates a shared reference. Multiple readers can coexist.
  `&mut audio` creates an exclusive reference. While it is in use here,
  access the vector through it. C++ reference types alone don't enforce
  this separation.
- In a parameter, `&mut Vec<f32>` names the reference type. In
  `let edit`, the binding stays fixed while the referenced vector
  can change. Method calls and indexing follow the reference for you.
- `&mut audio[i]` borrows a single sample. Leading `*` dereferences
  that reference. The separate operator `*=` multiplies the stored
  value by the factor and writes back. The loop stops at the length.
- Passing `edit` to `apply` implicitly lends the vector again for the
  call. This short **reborrow** allows `edit.len()` afterward.
  `capacity()` reports room for elements. Equal capacities alone cannot
  establish that the storage stayed in place. `Vec::new()` starts empty.

Where does the shared read finish? Try this expected failure.

```bash
cp "$PACKET/overlap.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0502
```

Move the entire `before` print to finish reading before the exclusive
borrow starts. Compare [borrow.rs](borrow.rs). Mark the last use of
`edit` and predict when direct access to `audio` resumes.

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task L.** Change the gain on the two mono frames to half. Pass the
original buffer, preserve its storage and keep the empty call. Predict
the caller's values after return. What would a negative gain do?
Keep the supplied view and print statements. Check your own source
as well as its output. The checker builds a temporary test copy twice,
with and without optimization. It compares the address of the caller's
samples across your edit, then calls your helper with three samples in
a vector with spare capacity and with an empty vector. A failed check
stops the command. We revisit writing tests at I.25.

```bash
cargo +1.88.0 run --locked --offline --bin tone
python3 "$PACKET/verify.py" borrow src/main.rs
```

## I.11 · What does index two separate?

Interleave left [0.5, 0.25] with right [−0.25, −0.5] by writing one
left and one right sample per frame on paper. Then write the same data
as **planes**, all left followed by all right. Compare [planes.rs](planes.rs).

A **slice** views contiguous elements. Think of a slice reference as
a pointer plus length, like a dynamic C++20 span with Rust borrow
rules. `&[f32]` shares access and `&mut [f32]` gives exclusive access.
Here a borrowed array becomes a slice reference at the call. The
range `[..3]` selects indices 0 through 2. The leading `&` in
`&stereo[..3]` borrows the selected region for reading. The `&mut` in
`&mut planes[..3]` borrows it exclusively for writing. Check that the
range fits. `[0.0; 4]` makes an array of four zeros.

In `route`, `is_multiple_of(2)` tests for complete pairs. Prefix
`!` negates a Boolean, `||` means logical OR and `!=` means unequal.
An early `return false` rejects a bad shape before writing anything.
For a valid shape, `split_at_mut(frames)` returns a pair of disjoint
mutable slices. The pattern `(left, right)` binds both at once.
Trace the indices in the loop. Why can both slices be edited?

`fill` replaces every element of a slice. The `:?` format requests a
debug display, useful for short arrays. Predict all four output lines.

```bash
cp "$PACKET/planes.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
cargo +1.88.0 run --locked --offline --bin tone
```

**Task P.** Silence only the right plane after routing. Keep the initial
traces and both calls. What remains after the odd-length request?
Explain what a split at index two would isolate in the original input.

```bash
cargo +1.88.0 run --locked --offline --bin tone > planes.txt && python3 "$PACKET/verify.py" planes < planes.txt
```

## I.12 · How long can you keep a frame?

Return to interleaved storage. Check the fixed inputs by inspection
before calling the helpers. The program has two complete stereo frames
and the cue has one. `first` requires at least one complete frame.
With fewer than two samples its indexing would panic.

Read [dangling.rs](dangling.rs). In the return type of `first`, Rust
can infer a borrowing relationship from the single input reference.
This omission of lifetime names is **elision**. A result must be usable
for that input borrow. `[..]` selects all elements. Which array would
the returned slice refer to after the function exits?

With two inputs, `select` spells out the relationship. `<'a>` declares
a lifetime parameter. `&'a [f32]` on both program and result links their
borrows. The cue has its own inferred lifetime. In `main`, the inner
block yields the selected reference and then the local preview goes
away. Predict which storage still exists at the final print.

```bash
cp "$PACKET/dangling.rs" src/main.rs
cargo +1.88.0 check --locked --offline --bin tone
rustc +1.88.0 --explain E0515
```

That failure is expected. Replace the body of `first` with a borrow
of the first two elements of its input. Compare [frame.rs](frame.rs).

```bash
cargo +1.88.0 run --locked --offline --bin tone
```

**Task F.** For programs of at least two complete frames, return
exactly the second frame from `select`. Keep `first`, the cue and
the lifetime relationship. The range `[k..]` starts at index `k`
and runs to the end. How many samples must you skip? Explain why
a lifetime annotation could never rescue the local scratch array.

```bash
cargo +1.88.0 run --locked --offline --bin tone > frame.txt && python3 "$PACKET/verify.py" frame < frame.txt
```

These terminal checks compare output only for the given inputs. Review
your edits and predictions against the [worked answers](answers/BORROWS.md).
Keep the same project for [I.13–16](STATE.md), where fields carry state between calls.

[Moves and copies](https://doc.rust-lang.org/1.88.0/reference/expressions.html#move-and-copied-types)
· [Destructors](https://doc.rust-lang.org/1.88.0/reference/destructors.html)
· [C++ move](https://en.cppreference.com/w/cpp/utility/move.html)
· [Slice splitting](https://doc.rust-lang.org/1.88.0/std/primitive.slice.html#method.split_at_mut)
· [Lifetime elision](https://doc.rust-lang.org/1.88.0/reference/lifetime-elision.html)
