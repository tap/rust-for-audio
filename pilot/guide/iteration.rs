struct Gain {
    factor: f32,
}

trait Stage {
    fn tick(&mut self, x: f32) -> f32;
}

impl Stage for Gain {
    fn tick(&mut self, x: f32) -> f32 {
        x * self.factor
    }
}

fn main() {
    let mut gain = Gain { factor: 0.5 };
    let mut data = vec![0.5_f32, -0.25];
    for x in data.iter() {
        println!("{x}");
    }
    for x in data.iter_mut() {
        *x = gain.tick(*x);
    }
    for x in data {
        println!("{x}");
    }
}
