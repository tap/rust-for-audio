// ANCHOR: delay
struct Delay<const N: usize> {
    cells: [f32; N],
    next: usize,
}

impl<const N: usize> Delay<N> {
    fn new() -> Self {
        Self {
            cells: [0.0; N],
            next: 0,
        }
    }

    fn tick(&mut self, x: f32) -> f32 {
        if N == 0 {
            return x;
        }
        let y = self.cells[self.next];
        self.cells[self.next] = x;
        self.next = (self.next + 1) % N;
        y
    }
}

fn main() {
    let mut line: Delay<2> = Delay::<2>::new();
    let mut audio = [0.5, 0.0, 0.0, 0.0];
    for x in &mut audio {
        *x = line.tick(*x);
    }
    println!("pulse {audio:?}");
    let mut wire = Delay::<0>::new();
    println!("wire {}", wire.tick(-0.25));
}
// ANCHOR_END: delay
