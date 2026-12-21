struct Gain {
    factor: f32,
    frames: usize,
}

trait Stage {
    fn tick(&mut self, x: f32) -> f32;
}

impl Stage for Gain {
    fn tick(&mut self, x: f32) -> f32 {
        self.frames += 1;
        x * self.factor
    }
}

fn main() {
    let mut gain = Gain {
        factor: 0.5,
        frames: 0,
    };
    let mut data = vec![0.5_f32, -0.25];
    for x in data.iter() {
        println!("{x}");
    }
    let channel: &mut [f32] = data.as_mut_slice();
    for x in channel.iter_mut() {
        *x = gain.tick(*x);
    }
    for x in data {
        println!("{x}");
    }
    println!("frames {}", gain.frames);
}
