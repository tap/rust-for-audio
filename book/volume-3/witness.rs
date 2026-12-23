// ANCHOR: witness
fn main() {
    let mut stage = Stage::reset();
    let [a, b, c, d] = [0.5, -0.25, 0.0, 0.0].map(|x| stage.tick(x));
    println!("{a} {b} {c} {d}");
}
// ANCHOR_END: witness
