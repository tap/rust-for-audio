// ANCHOR: planes
fn route(input: &[f32], output: &mut [f32]) -> bool {
    if !input.len().is_multiple_of(2) || output.len() != input.len() {
        return false;
    }
    let frames = input.len() / 2;
    let (left, right) = output.split_at_mut(frames);
    for i in 0..frames {
        left[i] = input[2 * i];
        right[i] = input[2 * i + 1];
    }
    true
}

fn main() {
    let stereo = [0.5_f32, -0.25, 0.25, -0.5];
    let mut planes = [0.0; 4];
    if route(&stereo, &mut planes) {
        println!("planes {planes:?}");
        let (left, right) = planes.split_at_mut(2);
        right.fill(0.0);
        println!("left {left:?} right {right:?}");
    }
    let accepted = route(&stereo[..3], &mut planes[..3]);
    println!("odd {accepted} retained {planes:?}");
}
// ANCHOR_END: planes
