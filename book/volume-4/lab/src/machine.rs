use crate::language::{Checked, Kind, Node};

// ANCHOR: reference
pub fn reference(source: &Checked, input: &[f32]) -> Vec<f32> {
    fn apply(node: &Node, data: &mut [f32]) {
        match &node.kind {
            Kind::Gain(q) => data.iter_mut().for_each(|x| *x *= *q as f32 / 8.0),
            Kind::Delay(n) => {
                let k = data.len().min(*n as usize);
                data.rotate_right(k);
                data[..k].fill(0.0);
            }
            Kind::Then(a, b) => {
                apply(a, data);
                apply(b, data);
            }
        }
    }
    let mut samples = input.to_vec();
    for x in &mut samples {
        if !(-1.0..=1.0).contains(x) {
            *x = 0.0;
        }
    }
    apply(source.tree(), &mut samples);
    samples
}
// ANCHOR_END: reference

// ANCHOR: lower
#[derive(Debug, Clone, PartialEq)]
pub enum Op {
    Scale(f32),
    Ring { base: usize, len: usize },
}

#[derive(Debug, Clone, PartialEq)]
pub struct Plan {
    ops: Vec<Op>,
    slots: usize,
}

impl Plan {
    pub fn lower(source: &Checked) -> Self {
        let mut code = Self {
            ops: Vec::new(),
            slots: 0,
        };
        code.visit(source.tree());
        code
    }
    fn visit(&mut self, node: &Node) {
        match &node.kind {
            Kind::Gain(q) => self.ops.push(Op::Scale(*q as f32 / 8.0)),
            Kind::Delay(n) => {
                let len = *n as usize;
                self.ops.push(Op::Ring {
                    base: self.slots,
                    len,
                });
                self.slots += len;
            }
            Kind::Then(a, b) => {
                self.visit(a);
                self.visit(b);
            }
        }
    }

    pub fn latency(&self) -> usize {
        self.slots
    }
    pub fn ops(&self) -> &[Op] {
        &self.ops
    }
    pub fn simplify(&mut self) {
        self.ops.retain(|op| *op != Op::Scale(1.0));
    }
}
// ANCHOR_END: lower

// ANCHOR: execute
#[derive(Debug)]
pub struct Machine {
    pub(crate) plan: Plan,
    history: [f32; 128],
    cursors: [usize; 16],
    pub replaced: usize,
}
impl Machine {
    pub fn start(plan: Plan) -> Self {
        Self {
            plan,
            history: [0.0; 128],
            cursors: [0; 16],
            replaced: 0,
        }
    }
    pub fn tick(&mut self, mut x: f32) -> f32 {
        if !x.is_finite() || x.abs() > 1.0 {
            x = 0.0;
            self.replaced = self.replaced.saturating_add(1);
        }
        for (i, op) in self.plan.ops.iter().enumerate() {
            match *op {
                Op::Scale(f) => x *= f,
                Op::Ring { base, len } => {
                    let cursor = &mut self.cursors[i];
                    std::mem::swap(&mut x, &mut self.history[base + *cursor]);
                    *cursor = (*cursor + 1) % len;
                }
            }
        }
        x
    }
    pub fn render(&mut self, input: &[f32]) -> Vec<f32> {
        input.iter().map(|x| self.tick(*x)).collect()
    }
    // All streams in this model have the same format. Only an unchanged
    // session's identical plan may reuse this value-only history.
    pub(crate) fn inherit(&mut self, old: &Self) -> bool {
        if self.plan != old.plan {
            return false;
        }
        self.history = old.history;
        self.cursors = old.cursors;
        true
    }
}
// ANCHOR_END: execute
