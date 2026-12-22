// ANCHOR: owner
fn main() {
    let mut audio = vec![0.0_f32, 0.0625, 0.0, -0.0625, 0.0];
    let copied = audio[1];
    let master = audio;
    let frames = master.len();
    audio = vec![0.0];
    let mut monitor = master.clone();
    monitor[0] = copied * 0.25;
    println!("frames {frames} reset {}", audio[0]);
    println!("copy {copied} master {} monitor {}", master[0], monitor[0]);
}
// ANCHOR_END: owner
