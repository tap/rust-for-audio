// ANCHOR: library_delay
/// Delay by N mono frames. N = 0 passes the input through.
pub struct Delay<const N: usize> {
    cells: [f32; N],
    next: usize,
}

impl<const N: usize> Default for Delay<N> {
    fn default() -> Self {
        Self::new()
    }
}

impl<const N: usize> Delay<N> {
    /// Start with a silent history.
    pub fn new() -> Self {
        Self {
            cells: [0.0; N],
            next: 0,
        }
    }

    /// Read the old sample before storing its replacement.
    ///
    /// ```
    /// use tone_dsp::Delay;
    /// let mut line = Delay::<1>::new();
    /// assert_eq!(line.tick(0.25), 0.0);
    /// assert_eq!(line.tick(0.0), 0.25);
    /// ```
    pub fn tick(&mut self, x: f32) -> f32 {
        if N == 0 {
            return x;
        }
        let y = self.cells[self.next];
        self.cells[self.next] = x;
        self.next = (self.next + 1) % N;
        y
    }
}
// ANCHOR_END: library_delay
