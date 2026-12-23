#![cfg_attr(not(feature = "host"), no_std)]
#![forbid(unsafe_code)]

#[cfg(feature = "host")]
pub mod host;
pub mod plan;

// ANCHOR: sample
/// Mono, 1:1. Reset returns the stream to initial silence, preserving parameters.
pub trait Stage {
    fn tick(&mut self, input: f32) -> f32;
    fn reset(&mut self);
}

pub struct Gain(pub f32);
impl Stage for Gain {
    fn tick(&mut self, input: f32) -> f32 {
        input * self.0
    }
    fn reset(&mut self) {}
}

pub struct Delay<const N: usize> {
    ring: [f32; N],
    next: usize,
}
impl<const N: usize> Default for Delay<N> {
    fn default() -> Self {
        Self {
            ring: [0.0; N],
            next: 0,
        }
    }
}
impl<const N: usize> Stage for Delay<N> {
    fn tick(&mut self, input: f32) -> f32 {
        if N == 0 {
            return input;
        }
        let out = self.ring[self.next];
        self.ring[self.next] = input;
        self.next = (self.next + 1) % N;
        out
    }
    fn reset(&mut self) {
        *self = Self::default();
    }
}

pub fn process(stage: &mut (impl Stage + ?Sized), frames: &mut [f32]) {
    for sample in frames {
        *sample = stage.tick(*sample);
    }
}
// ANCHOR_END: sample

// ANCHOR: chain
pub struct Strip<S>(pub S);
pub struct Chain<L, R>(pub L, pub R);

impl<L: Stage, R: Stage> Stage for Chain<L, R> {
    fn tick(&mut self, x: f32) -> f32 {
        self.1.tick(self.0.tick(x))
    }
    fn reset(&mut self) {
        self.0.reset();
        self.1.reset();
    }
}

impl<L: Stage, R: Stage> core::ops::BitOr<Strip<R>> for Strip<L> {
    type Output = Strip<Chain<L, R>>;
    fn bitor(self, rhs: Strip<R>) -> Self::Output {
        Strip(Chain(self.0, rhs.0))
    }
}
// ANCHOR_END: chain

// ANCHOR: stereo
pub struct Pair<L, R>(pub L, pub R);
impl<L: Stage, R: Stage> Pair<L, R> {
    pub fn frame(&mut self, [l, r]: [f32; 2]) -> [f32; 2] {
        [self.0.tick(l), self.1.tick(r)]
    }
}
// ANCHOR_END: stereo

// ANCHOR: hop
#[derive(Default)]
pub struct Steady {
    collect: [f32; 4],
    ready: [f32; 4],
    used: usize,
}
impl Stage for Steady {
    fn tick(&mut self, x: f32) -> f32 {
        self.collect[self.used] = x;
        self.used += 1;
        if self.used == 4 {
            self.ready = self.collect; // The block transform is identity.
            self.used = 0;
        }
        self.ready[self.used]
    }
    fn reset(&mut self) {
        *self = Self::default();
    }
}
// ANCHOR_END: hop

// ANCHOR: layout
pub fn planar(data: &[f32], out: &mut [f32]) -> bool {
    if data.len() % 2 != 0 || data.len() != out.len() {
        return false;
    }
    let (left, right) = out.split_at_mut(data.len() / 2);
    for (i, frame) in data.chunks_exact(2).enumerate() {
        left[i] = frame[0];
        right[i] = frame[1];
    }
    true
}
pub fn weave(data: &[f32], out: &mut [f32]) -> bool {
    if data.len() % 2 != 0 || data.len() != out.len() {
        return false;
    }
    let (left, right) = data.split_at(data.len() / 2);
    for (i, frame) in out.chunks_exact_mut(2).enumerate() {
        frame.copy_from_slice(&[left[i], right[i]]);
    }
    true
}
// ANCHOR_END: layout

// ANCHOR: shaper
#[derive(Default)]
pub struct DoubleRate {
    previous: f32,
    midpoint_cube: f32,
}
fn cube(x: f32) -> f32 {
    x * x * x
}
impl Stage for DoubleRate {
    fn tick(&mut self, x: f32) -> f32 {
        let interpolated = (self.previous + x) * 0.5;
        let next = cube(interpolated);
        let out = 0.25 * self.midpoint_cube + 0.5 * cube(self.previous) + 0.25 * next;
        self.previous = x;
        self.midpoint_cube = next;
        out
    }
    fn reset(&mut self) {
        *self = Self::default();
    }
}
// ANCHOR_END: shaper

// ANCHOR: ports
pub trait Port {
    type Input;
    type Output;
    fn pass(&mut self, input: Self::Input) -> Self::Output;
}
pub struct Duplicate;
impl Port for Duplicate {
    type Input = f32;
    type Output = [f32; 2];
    fn pass(&mut self, x: f32) -> [f32; 2] {
        [x, x]
    }
}
pub struct Left;
impl Port for Left {
    type Input = [f32; 2];
    type Output = f32;
    fn pass(&mut self, [l, _]: [f32; 2]) -> f32 {
        l
    }
}
pub fn join<A, B>(a: &mut A, b: &mut B, x: A::Input) -> B::Output
where
    A: Port,
    B: Port<Input = A::Output>,
{
    b.pass(a.pass(x))
}
// ANCHOR_END: ports

// ANCHOR: scratch
#[derive(Default)]
pub struct Work {
    buf: [f32; 16],
}
impl Work {
    pub fn render<'a>(&'a mut self, stage: &mut impl Stage, input: &[f32]) -> Option<&'a [f32]> {
        let active = self.buf.get_mut(..input.len())?;
        active.copy_from_slice(input);
        process(stage, active);
        Some(active)
    }
}
// ANCHOR_END: scratch

// ANCHOR: lanes
#[inline(never)]
pub fn trim(buf: &mut [f32], level: f32) {
    for s in buf {
        *s *= level;
    }
}
// ANCHOR_END: lanes
