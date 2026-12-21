pub trait Stage {
    fn tick(&mut self, input: f32) -> f32;
}

pub struct Pole {
    pub state: f32,
}

impl Stage for Pole {
    fn tick(&mut self, input: f32) -> f32 {
        self.state += 0.25 * (input - self.state);
        self.state
    }
}
