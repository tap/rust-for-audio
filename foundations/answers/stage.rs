// ANCHOR: stage
trait Stage {
    fn tick(&mut self, x: f32) -> f32;
    fn clear(&mut self) {}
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

    fn clear(&mut self) {
        self.y = 0.0;
    }
}

fn gain_block(gain: &mut Gain, block: &mut [f32]) {
    for x in block {
        *x = gain.tick(*x);
    }
}

fn pole_block(pole: &mut Pole, block: &mut [f32]) {
    for x in block {
        *x = pole.tick(*x);
    }
}

fn main() {
    let mut gain = Gain(0.5);
    gain.clear();
    let mut input = [1.0, 0.0, 0.0];
    gain_block(&mut gain, &mut input);
    println!("gain {input:?}");
    let mut a = Pole::default();
    let mut b = Pole::default();
    let mut split = input;
    pole_block(&mut a, &mut split[..1]);
    println!("silent {}", b.tick(0.0));
    pole_block(&mut a, &mut split[1..]);
    pole_block(&mut b, &mut input);
    println!("split {split:?} whole {input:?}");
    a.clear();
    println!("cleared {} continued {}", a.tick(0.0), b.tick(0.0));
}
// ANCHOR_END: stage
