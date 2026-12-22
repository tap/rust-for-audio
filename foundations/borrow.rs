// ANCHOR: borrow
fn apply(audio: &mut Vec<f32>, factor: f32) -> usize {
    let mut i = 0;
    while i < audio.len() {
        let sample = &mut audio[i];
        *sample *= factor;
        i += 1;
    }
    audio.capacity()
}

fn main() {
    let mut audio = vec![0.5_f32, -0.25];
    let view = &audio;
    println!("before {}", view[0]);
    let edit = &mut audio;
    let space = edit.capacity();
    let after = apply(edit, 0.25);
    println!(
        "capacity unchanged {} frames {}",
        space == after,
        edit.len()
    );
    println!("after {} {}", audio[0], audio[1]);
    let mut empty: Vec<f32> = Vec::new();
    apply(&mut empty, 0.5);
    println!("empty {}", empty.len());
}
// ANCHOR_END: borrow
