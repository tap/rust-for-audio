pub trait Stage {
    fn tick(&mut self, input: f32) -> f32;
}

pub struct Pole {
    pub state: f32,
}

impl Stage for Pole {
    fn tick(&mut self, input: f32) -> f32 {
        input
    }
}
