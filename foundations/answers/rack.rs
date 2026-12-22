// ANCHOR: rack
trait Stage {
    fn tick(&mut self, x: f32) -> f32;
}

struct Gain(f32);
struct Clip(f32);

impl Stage for Gain {
    fn tick(&mut self, x: f32) -> f32 {
        self.0 * x
    }
}

impl Stage for Clip {
    fn tick(&mut self, x: f32) -> f32 {
        x.clamp(-self.0, self.0)
    }
}

fn fixed<S: Stage>(stages: &mut [S], mut x: f32) -> f32 {
    for stage in stages {
        x = stage.tick(x);
    }
    x
}

fn route(stages: &mut [Box<dyn Stage>], mut x: f32) -> f32 {
    for stage in stages {
        x = stage.tick(x);
    }
    x
}

fn main() {
    let mut gains = [Gain(0.5), Gain(0.25)];
    println!("fixed {}", fixed(&mut gains, 0.5));
    let clip: Box<dyn Stage> = Box::new(Clip(0.125));
    let mut rack: Vec<Box<dyn Stage>> = vec![Box::new(Gain(0.5)), clip];
    println!("first {}", route(&mut rack, 0.5));
    rack.reverse();
    println!("reversed {}", route(&mut rack, 0.5));
}
// ANCHOR_END: rack
