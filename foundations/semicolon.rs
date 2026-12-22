// ANCHOR: shape
fn shape(x: f32) -> f32 {
    x * 0.5 - x * x * x;
}

fn main() {
    println!("shaped {:.6}", shape(0.5));
}
// ANCHOR_END: shape
