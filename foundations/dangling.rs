// ANCHOR: frame
fn first(block: &[f32]) -> &[f32] {
    let scratch = [block[0], block[1]];
    &scratch[..]
}

fn select<'a>(program: &'a [f32], cue: &[f32]) -> &'a [f32] {
    println!("cue {:?}", first(cue));
    first(program)
}

fn main() {
    let stereo = [0.5_f32, -0.25, 0.25, -0.5];
    let frame = {
        let preview = [0.125_f32, -0.125];
        select(&stereo, &preview)
    };
    println!("selected {frame:?}");
}
// ANCHOR_END: frame
