// ANCHOR: repairs
use relay::host::{Delivery, Reader};
use relay::plan::{Plan, SCORE};
use relay::{Chain, Gain, Stage, process};

pub fn monitor(input: &mut [f32]) {
    process(&mut Gain(1.0), input);
}

pub struct Offset(pub f32);
impl Stage for Offset {
    fn tick(&mut self, x: f32) -> f32 {
        x + self.0
    }
    fn reset(&mut self) {}
}
pub fn order(x: f32) -> f32 {
    Chain(Offset(0.125), Gain(0.5)).tick(x)
}

pub fn mute(data: &mut [f32]) -> bool {
    if data.len() % 2 != 0 {
        return false;
    }
    let mid = data.len() / 2;
    data[..mid].fill(0.0);
    true
}

pub fn mix(rx: &mut Reader<'_>) -> [f32; 3] {
    let mut gain = 1.0;
    let mut out = [0.0; 3];
    for (frame, sample) in out.iter_mut().enumerate() {
        *sample = 0.5 * gain;
        rx.before(frame as u32, &mut gain);
    }
    out
}

pub fn accept(mode: Delivery) -> bool {
    mode.rate == 48000
}

pub fn tail(x: [f32; 4]) -> [f32; 6] {
    let mut path = Plan::prepare(&SCORE).unwrap();
    let mut result = [x[0], x[1], x[2], x[3], 0.0, 0.0];
    let (a, b) = result.split_at_mut(2);
    process(&mut path, a);
    path.reset();
    process(&mut path, b);
    result
}
// ANCHOR_END: repairs
