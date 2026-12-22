// ANCHOR: library_pole
/// One pole starting at zero. The coefficient is fixed at one quarter.
#[derive(Default)]
pub struct Pole {
    y: f32,
}

impl Pole {
    /// Update the state and return the new sample.
    pub fn tick(&mut self, x: f32) -> f32 {
        self.y += 0.25 * (x - self.y);
        self.y
    }
}

#[cfg(test)]
mod tests {
    use super::Pole;

    #[test]
    fn state_is_local() {
        let mut a = Pole::default();
        let mut b = Pole::default();
        assert_eq!(a.tick(0.5), 0.125);
        assert_eq!(b.tick(0.0), 0.0);
        assert_eq!(a.y, 0.125);
    }
}
// ANCHOR_END: library_pole
