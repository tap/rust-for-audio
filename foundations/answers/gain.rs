// ANCHOR: gain
use std::f32::consts::FRAC_PI_2;

const PEAK: f32 = 0.25;

fn main() {
    let sample = FRAC_PI_2.sin() * PEAK;
    let mut gain = 1.0_f32;
    println!("dry {:.6}", sample * gain);
    gain = 0.25;
    {
        let gain = -gain * 0.5;
        println!("probe {:.6}", sample * gain);
    }
    println!("wet {:.6}", sample * gain);
}
// ANCHOR_END: gain
