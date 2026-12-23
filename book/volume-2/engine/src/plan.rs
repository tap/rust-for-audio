use crate::Stage;

// ANCHOR: recipe
#[derive(Clone, Copy)]
pub enum Op {
    Gain(i8),
    Delay(usize),
}

#[derive(Default)]
enum Unit {
    #[default]
    Wire,
    Scale(f32),
    Line {
        samples: [f32; 8],
        next: usize,
        size: usize,
    },
}

pub struct Plan {
    path: [Unit; 4],
}
impl Plan {
    pub fn prepare(ops: &[Op]) -> Option<Self> {
        if !(1..=4).contains(&ops.len()) {
            return None;
        }
        let mut path = [const { Unit::Wire }; 4];
        for (dst, op) in path.iter_mut().zip(ops) {
            *dst = match *op {
                Op::Gain(q @ -8..=8) => Unit::Scale(f32::from(q) / 8.0),
                Op::Delay(size @ 1..=8) => Unit::Line {
                    samples: [0.0; 8],
                    next: 0,
                    size,
                },
                _ => return None,
            };
        }
        Some(Self { path })
    }
}
impl Stage for Plan {
    fn tick(&mut self, mut x: f32) -> f32 {
        for unit in &mut self.path {
            match unit {
                Unit::Wire => {}
                Unit::Scale(k) => x *= *k,
                Unit::Line {
                    samples,
                    next,
                    size,
                } => {
                    core::mem::swap(&mut x, &mut samples[*next]);
                    *next = (*next + 1) % *size;
                }
            }
        }
        x
    }
    fn reset(&mut self) {
        for unit in &mut self.path {
            if let Unit::Line { samples, next, .. } = unit {
                samples.fill(0.0);
                *next = 0;
            }
        }
    }
}
// ANCHOR_END: recipe

// ANCHOR: witness
pub const SCORE: [Op; 2] = [Op::Gain(4), Op::Delay(2)];

pub fn witness() -> [f32; 4] {
    let mut graph = Plan::prepare(&SCORE).expect("fixed graph");
    [0.5, -0.25, 0.0, 0.0].map(|x| graph.tick(x))
}
// ANCHOR_END: witness
