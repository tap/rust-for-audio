// ANCHOR: envelope
fn process(audio: &mut [f32], count: &mut usize) {
    let gain = 0.5_f32;
    let scale = |x: f32| x * gain;
    for sample in audio {
        *sample = scale(*sample);
        *count += 1;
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
    println!("{:?}", deliver());
    println!("whole {output:?}");
}
// ANCHOR_END: envelope
