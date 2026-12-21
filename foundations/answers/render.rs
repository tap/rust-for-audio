// ANCHOR: render
mod writer;
use std::f32::consts::FRAC_PI_2;

fn render(gated: bool) {
    let frames = 960_u32;
    let gain = 0.0625_f32;
    let path = if gated {
        "out/gate.wav"
    } else {
        "out/tone.wav"
    };
    let mut sink = writer::open(path, frames);
    for i in 0..frames {
        let phase = FRAC_PI_2 * (i % 4) as f32;
        let mut sample = gain * phase.sin();
        if gated && (i == 0 || i + 1 == frames) {
            sample = 0.0;
        }
        sink.sample(sample);
    }
    sink.finish();
}

fn main() {
    render(false);
    render(true);
}
// ANCHOR_END: render
