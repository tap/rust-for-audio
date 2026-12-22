// ANCHOR: library
//! Offline stages for finite mono samples in full-scale units.

mod delay;
mod pole;

pub use delay::Delay;
pub use pole::Pole;

/// Return the optional absolute peak and sum of squares of a short block.
pub fn levels(block: &[f32]) -> (Option<f32>, Option<f32>) {
    let peak = if cfg!(feature = "peak") {
        Some(block.iter().map(|x| x.abs()).fold(0.0, f32::max))
    } else {
        None
    };
    let energy = if cfg!(feature = "energy") {
        Some(block.iter().map(|x| x * x).sum())
    } else {
        None
    };
    (peak, energy)
}
// ANCHOR_END: library
