// ANCHOR: workspace
use relay::{Gain, Stage, Work, process};
fn main() {
    let mut gain = Gain(0.5);
    let stage: &mut dyn Stage = &mut gain;
    let mut input = [0.5];
    process(stage, &mut input);
    let mut work = Work::default();
    let _ = work.render(stage, &input);
}
// ANCHOR_END: workspace
