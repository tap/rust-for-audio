// ANCHOR: note
enum Event {
    On(u8),
    Off(u8),
}

enum Wave {
    Ramp,
    Square,
}

fn level(wave: Wave, phase: f32) -> f32 {
    match wave {
        Wave::Ramp => 0.5 * phase,
        Wave::Square => {
            if phase < 0.5 {
                0.25
            } else {
                -0.25
            }
        }
    }
}

struct Gate {
    key: u8,
    open: bool,
}

impl Gate {
    fn apply(&mut self, event: Event) {
        if let Event::On(note) = event {
            self.key = note;
        }
        match event {
            Event::On(_) => self.open = true,
            Event::Off(note) => self.open = self.open && note != self.key,
        }
    }

    fn sample(&self, wave: Wave, phase: f32) -> f32 {
        if self.open { level(wave, phase) } else { 0.0 }
    }
}

fn main() {
    let mut gate = Gate {
        key: 0,
        open: false,
    };
    gate.apply(Event::On(69));
    println!("on {} {}", gate.key, gate.sample(Wave::Ramp, 0.25));
    gate.apply(Event::Off(81));
    println!("other {}", gate.sample(Wave::Square, 0.5));
    gate.apply(Event::Off(69));
    println!("off {}", gate.sample(Wave::Square, 0.75));
    gate.apply(Event::Off(81));
    println!("idle {}", gate.sample(Wave::Ramp, 0.25));
}
// ANCHOR_END: note
