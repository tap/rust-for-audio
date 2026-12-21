mod writer;

fn main() {
    let frames = 960;
    let gain = 0.0625_f32;
    let mut sink = writer::open("out/tone.wav", frames);
    for i in 0..frames {
        let phase = std::f32::consts::FRAC_PI_2 * (i % 4) as f32;
        sink.sample(gain * phase.sin());
    }
    sink.finish();
}
