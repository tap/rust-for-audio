//! Offline examples. No device I/O or live certification.
use core::sync::atomic::{AtomicU64, Ordering};

// ANCHOR: mailbox
/// A fresh ring for one stream, one gain, no target reuse.
#[derive(Default)]
pub struct Ring([AtomicU64; 4]);
pub struct Writer<'a> {
    ring: &'a Ring,
    next: usize,
    last: Option<u32>,
}
pub struct Reader<'a> {
    ring: &'a Ring,
    next: usize,
}
impl Ring {
    pub fn split(&mut self) -> (Writer<'_>, Reader<'_>) {
        *self = Self::default();
        (
            Writer {
                ring: self,
                next: 0,
                last: None,
            },
            Reader {
                ring: self,
                next: 0,
            },
        )
    }
}
#[derive(Debug, PartialEq)]
pub enum Reject {
    BadEvent,
    Full,
}
impl Writer<'_> {
    pub fn push(&mut self, frame: u32, eighths: u8) -> Result<(), Reject> {
        if eighths > 8 || self.last.is_some_and(|last| frame < last) {
            return Err(Reject::BadEvent);
        }
        let slot = &self.ring.0[self.next];
        if slot.load(Ordering::Acquire) != 0 {
            return Err(Reject::Full);
        }
        let word = (u64::from(frame) << 8) | (u64::from(eighths) + 1);
        slot.store(word, Ordering::Release);
        self.next = (self.next + 1) % 4;
        self.last = Some(frame);
        Ok(())
    }
}
#[derive(Default)]
pub struct Meter {
    pub inspected: usize,
    pub late: usize,
    pub applied: usize,
}
impl Reader<'_> {
    /// Consume at most two heads per frame. Equal timestamps keep FIFO order.
    pub fn before(&mut self, frame: u32, gain: &mut f32) -> Meter {
        let mut m = Meter::default();
        for _ in 0..2 {
            let slot = &self.ring.0[self.next];
            let word = slot.load(Ordering::Acquire);
            m.inspected += 1;
            if word == 0 {
                break;
            }
            let when = (word >> 8) as u32;
            if when > frame {
                break;
            }
            if when == frame {
                *gain = f32::from(word as u8 - 1) / 8.0;
                m.applied += 1;
            } else {
                m.late += 1;
            }
            slot.store(0, Ordering::Release);
            self.next = (self.next + 1) % 4;
        }
        m
    }
}
// ANCHOR_END: mailbox

// ANCHOR: pacing
pub struct Delivery {
    pub rate: u32,
    pub channels: u16,
    pub frames: u32,
}
impl Delivery {
    pub fn matches(&self) -> bool {
        self.rate == 48000 && self.channels == 1 && self.frames == 64
    }
}
#[derive(Default)]
pub struct Stream {
    stopped: bool,
}
impl Stream {
    /// Offline rehearsal, with a fixed backing buffer even on a bad report.
    pub fn fill(&mut self, valid: usize, out: &mut [f32; 64]) -> bool {
        if self.stopped || valid != 64 {
            self.stopped = true;
            out.fill(0.0);
            return false;
        }
        out.fill(0.125);
        true
    }
}
// ANCHOR_END: pacing

// ANCHOR: handle
use std::cell::Cell;

pub struct Guard<'a> {
    destroyed: &'a Cell<u32>,
    healthy: bool,
}
impl<'a> Guard<'a> {
    pub fn new(destroyed: &'a Cell<u32>) -> Self {
        Self {
            destroyed,
            healthy: true,
        }
    }
    pub fn call(&mut self, input: &[f32], output: &mut [f32], late_fault: bool) -> bool {
        output.fill(0.0);
        if !self.healthy
            || !(1..=64).contains(&input.len())
            || input.len() != output.len()
            || input.iter().any(|x| !x.is_finite() || x.abs() > 1.0)
        {
            return false;
        }
        output.copy_from_slice(input);
        if late_fault {
            self.healthy = false;
            output.fill(0.0);
            return false;
        }
        true
    }
}
impl Drop for Guard<'_> {
    fn drop(&mut self) {
        self.destroyed.set(self.destroyed.get().saturating_add(1));
    }
}
// ANCHOR_END: handle
