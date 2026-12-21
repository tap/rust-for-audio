// ANCHOR: borrowed
fn main() {
    let samples = vec![0.5_f32, -0.5];
    let next = &samples;
    println!("{next:?}");
    println!("{samples:?}");
}
// ANCHOR_END: borrowed
