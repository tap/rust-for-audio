// ANCHOR: buffer
fn main() {
    let cycle = [0.0_f32, 0.0625, 0.0, -0.0625];
    let frames = 5_usize;
    let mut audio: Vec<f32> = Vec::with_capacity(8);
    while audio.len() < frames {
        let i = audio.len() % cycle.len();
        audio.push(cycle[i]);
    }
    let mut peak = (0.0_f32, 0_usize);
    let mut i = 0;
    loop {
        if i == audio.len() {
            break;
        }
        let sample = audio[i];
        println!("frame {i} {sample:.6}");
        if sample.abs() > peak.0 {
            peak = (sample.abs(), i);
        }
        i += 1;
    }
    println!("peak {:.6} at {}", peak.0, peak.1);
}
// ANCHOR_END: buffer
