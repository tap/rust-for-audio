// ANCHOR: meter
fn meter(audio: &[f32]) -> (f32, f32) {
    if audio.is_empty() {
        return (0.0, 0.0);
    }
    let mut peak = 0.0_f32;
    for sample in audio {
        peak = peak.max(sample.abs());
    }
    let energy: f32 = audio.iter().map(|x| *x * *x).sum();
    (peak, (energy / audio.len() as f32).sqrt())
}

fn center(audio: &mut [f32]) {
    if audio.is_empty() {
        return;
    }
    let sum: f32 = audio.iter().sum();
    let mean = sum / audio.len() as f32;
    for sample in audio.iter_mut() {
        *sample -= mean;
    }
}

fn main() {
    let audio = vec![-0.5_f32, 0.25];
    let mut visits = 0;
    let _pending = audio.iter().map(|x| {
        visits += 1;
        -*x
    });
    println!("visits {visits}");
    println!("symmetric {:?}", meter(&[0.5, -0.5]));
    println!("asymmetric {:?}", meter(&audio));
    let mut offset = vec![0.5, 0.25];
    center(&mut offset);
    println!("centered {offset:?}");
    let inverse: Vec<f32> = audio.iter().map(|x| -*x).collect();
    let count = audio.len();
    let mix: Vec<f32> = audio
        .into_iter()
        .zip(inverse)
        .map(|(a, b)| 0.5 * (a + b))
        .collect();
    println!("frames {count} mix {mix:?}");
}
// ANCHOR_END: meter
