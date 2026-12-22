// ANCHOR: scope
use tone_dsp::{Delay, Pole, levels};

fn main() {
    let mut line = Delay::<3>::new();
    let mut pole = Pole::default();
    let impulse = [0.5, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0];
    println!("{:?}", levels(&impulse));
    for (frame, x) in impulse.into_iter().enumerate() {
        println!("{frame} {:.17} {:.17}", line.tick(x), pole.tick(x));
    }
}
// ANCHOR_END: scope
