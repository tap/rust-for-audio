// ANCHOR: repairs
use relay::host::{Delivery, Reader};
use relay::plan::{Plan, SCORE};
use relay::{Chain, Gain, Stage, process};

pub fn monitor(input: &mut [f32]) {
    process(&mut Gain(0.25), input);
}

pub struct Offset(pub f32);
impl Stage for Offset {
    fn tick(&mut self, x: f32) -> f32 {
        x + self.0
    }
    fn reset(&mut self) {}
}
pub fn order(x: f32) -> f32 {
    Chain(Gain(0.25), Offset(0.125)).tick(x)
}

pub fn mute(data: &mut [f32]) -> bool {
    if data.len() % 2 != 0 {
        return false;
    }

    data[..].fill(0.0);
    true
}

pub fn mix(rx: &mut Reader<'_>) -> [f32; 3] {
    let mut gain = 1.0;
    let mut out = [0.0; 3];
    for (frame, sample) in out.iter_mut().enumerate() {
        rx.before(frame as u32 + 1, &mut gain);
        *sample = 0.5 * gain;
    }
    out
}

pub fn accept(mode: Delivery) -> bool {
    mode.channels == 1 && mode.frames == 64
}

pub fn tail(x: [f32; 4]) -> [f32; 6] {
    let mut path = Plan::prepare(&SCORE).unwrap();
    let mut result = [x[0], x[1], x[2], x[3], 0.0, 0.0];
    let (a, b) = result.split_at_mut(2);
    process(&mut path, a);
    process(&mut path, &mut b[..2]);
    result
}
// ANCHOR_END: repairs
