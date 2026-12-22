// ANCHOR: phase
#[derive(Clone, Copy)]
struct Hertz(f32);
#[derive(Clone, Copy)]
struct SampleRate(f32);

struct Osc {
    phase: f32,
    pitch: Hertz,
    rate: SampleRate,
}

impl Osc {
    fn phase(&self) -> f32 {
        self.phase
    }

    fn fill(&mut self, out: &mut [f32]) {
        for sample in out {
            *sample = 0.5 * self.phase();
            self.phase = (self.phase + self.pitch.0 / self.rate.0).fract();
        }
    }
}

struct Take {
    samples: Vec<f32>,
    end: f32,
}

impl Take {
    fn finish(self) -> Vec<f32> {
        self.samples
    }
}

fn render(mut osc: Osc, cut: usize) -> Take {
    let mut samples = vec![0.0; 4];
    let (first, rest) = samples.split_at_mut(cut);
    osc.fill(first);
    osc.phase = 0.0;
    osc.fill(rest);
    Take {
        samples,
        end: osc.phase(),
    }
}

fn start() -> Osc {
    Osc {
        phase: 0.0,
        pitch: Hertz(12_000.0),
        rate: SampleRate(48_000.0),
    }
}

fn main() {
    let split = render(start(), 2);
    let full = render(start(), 4);
    let audio = split.samples;
    println!("split {audio:?} ends {}", split.end);
    println!("full ends {}", full.end);
    println!("full {:?}", split.finish());
}
// ANCHOR_END: phase
