// ANCHOR: envelope
fn process(audio: &mut [f32], count: &mut usize) {
    let gain = 0.5_f32;
    let scale = |x: f32| x * gain;
    let mut envelope = |sample: f32| {
        let level = if (*count).is_multiple_of(2) { 0.5 } else { 1.0 };
        *count += 1;
        scale(sample) * level
    };
    for sample in audio {
        *sample = envelope(*sample);
    }
}

fn main() {
    let mut block = vec![0.5, -0.25, -0.5, 0.25];
    let mut count = 0;
    process(&mut block[..1], &mut count);
    process(&mut block[1..], &mut count);
    println!("frames {count} split {block:?}");
    let inspect = move || block.len();
    println!("length {} {}", inspect(), inspect());
    let mut send = vec![0.5, -0.25, -0.5, 0.25];
    let mut restart = 0;
    process(&mut send, &mut restart);
    let deliver = move || send;
    let output = deliver();
    println!("whole {output:?}");
}
// ANCHOR_END: envelope
