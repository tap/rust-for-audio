// ANCHOR: owner
fn main() {
    let mut audio = vec![0.0_f32, 0.0625, 0.0, -0.0625, 0.0];
    let copied = audio[1];
    let master = audio;
    let frames = master.len();
    audio = vec![0.0];
    let mut monitor = master.clone();
    monitor[1] *= 0.25;
    println!("frames {frames} reset {}", audio[0]);
    println!("copy {copied} master {} monitor {}", master[1], monitor[1]);
}
// ANCHOR_END: owner
