//! Separately compiled, ahead-of-time Rust fixtures. No generated code.
#![forbid(unsafe_code)]

// ANCHOR: scale
#[inline(never)]
pub extern "C" fn scale(x: f32, gain: f32) -> f32 {
    x * gain
}

#[inline(never)]
pub extern "C" fn witness(x: f32, gain: f32) -> f32 {
    x * gain - 1.0
}
// ANCHOR_END: scale

// ANCHOR: block
#[inline(never)]
pub fn block(input: &[f32], output: &mut [f32], gain: f32) -> bool {
    if input.len() > 128 || input.len() != output.len() {
        return false;
    }
    for (y, &x) in output.iter_mut().zip(input) {
        *y = x * gain;
    }
    true
}
// ANCHOR_END: block

// ANCHOR: state
#[derive(Default)]
pub struct Two {
    history: [f32; 2],
}

impl Two {
    #[inline(never)]
    pub fn tick(&mut self, input: f32) -> f32 {
        let [a, b] = self.history;
        self.history = [b, input * 0.5];
        a
    }

    pub fn reset(&mut self) {
        *self = Self::default();
    }
}
// ANCHOR_END: state
