// ANCHOR: runner
trait Stage {
    fn tick(&mut self, x: f32) -> f32;
}

struct Gain(f32);

impl Stage for Gain {
    fn tick(&mut self, x: f32) -> f32 {
        self.0 * x
    }
}

#[derive(Default)]
struct Pole {
    y: f32,
}

impl Stage for Pole {
    fn tick(&mut self, x: f32) -> f32 {
        self.y += 0.25 * (x - self.y);
        self.y
    }
}

fn run<S>(stage: &mut S, block: &mut [f32])
where
    S: Stage,
{
    for x in block {
        *x = stage.tick(*x);
    }
}

fn chain<A: Stage, B: Stage>(first: &mut A, second: &mut B, block: &mut [f32]) {
    run(first, block);
    run(first, block);
    let _ = second;
}

fn main() {
    let mut gain = Gain(0.5);
    let mut pole = Pole::default();
    let mut input = [1.0, 0.0, 0.0];
    chain(&mut gain, &mut pole, &mut input[..1]);
    chain(&mut gain, &mut pole, &mut input[1..]);
    println!("out {input:?} state {}", pole.y);
}
// ANCHOR_END: runner
