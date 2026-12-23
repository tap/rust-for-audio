//! Single-controller, offline sequencing experiment. All ownership stays in Rust.
//! No callback, native executable, live queue, or synchronisation protocol.
use crate::language::{Checked, Fault};
use crate::machine::{Machine, Plan};

// ANCHOR: job
use std::sync::Arc;
pub struct Request(u64, Arc<()>, Result<String, Fault>);
pub struct Answer(u64, Result<Machine, Fault>, Arc<()>);

impl Request {
    pub fn prepare(self) -> Answer {
        let built = self
            .2
            .and_then(|text| Checked::read(&text))
            .map(|tree| Machine::start(Plan::lower(&tree)));
        Answer(self.0, built, self.1)
    }
}

#[derive(Default)]
pub struct Studio {
    owner: Arc<()>,
    desired: u64,
    pending: Option<(u64, Machine)>,
    active: Option<(u64, Machine)>,
    retired: Option<(u64, Machine)>,
}
#[derive(Debug, PartialEq)]
pub enum Status {
    Stale,
    Error(Fault),
    Prepared,
    NoCandidate,
    Full,
    Installed(u64),
}

impl Studio {
    pub fn request(&mut self, text: &str) -> Option<Request> {
        let next = self.desired.checked_add(1)?;
        self.desired = next;
        self.pending = None; // Control-side cancellation
        let source = if text.len() <= 1024 {
            Ok(text.to_owned())
        } else {
            Err(Fault(1024, "bytes"))
        };
        Some(Request(next, Arc::clone(&self.owner), source))
    }
    pub fn complete(&mut self, answer: Answer) -> Status {
        if answer.0 != self.desired || !Arc::ptr_eq(&answer.2, &self.owner) {
            return Status::Stale;
        }
        match answer.1 {
            Ok(machine) => {
                self.pending = Some((answer.0, machine));
                Status::Prepared
            }
            Err(error) => Status::Error(error),
        }
    }
    // ANCHOR_END: job

    // ANCHOR: install
    pub fn boundary(&mut self) -> Status {
        if self.retired.is_some() {
            return Status::Full;
        }
        let Some((id, _)) = self.pending.as_ref() else {
            return Status::NoCandidate;
        };
        if *id != self.desired {
            return Status::Stale;
        }
        let status = Status::Installed(*id);
        self.retired = self.active.take();
        self.active = self.pending.take();
        status
    }
    pub fn active(&self) -> Option<u64> {
        self.active.as_ref().map(|a| a.0)
    }
    pub fn tick(&mut self, x: f32) -> Option<f32> {
        self.active.as_mut().map(|a| a.1.tick(x))
    }
    pub fn reclaim(&mut self) -> Option<u64> {
        self.retired.take().map(|a| a.0)
    }
    // ANCHOR_END: install
}

// ANCHOR: resume
pub fn resume_same_session(next: &mut Machine, old: &Machine, same_ids: bool) -> bool {
    same_ids && next.inherit(old)
}

pub fn fade(
    a: &[f32],
    b: &[f32],
    latencies: [usize; 2],
    costs: [u32; 3],
    limit: u32,
) -> Option<Vec<f32>> {
    let cost = costs.iter().try_fold(0_u32, |sum, c| sum.checked_add(*c))?;
    if a.len() != b.len()
        || !(2..=128).contains(&a.len())
        || latencies[0] != latencies[1]
        || cost > limit
    {
        return None;
    }
    if a.iter().chain(b).any(|x| !x.is_finite() || x.abs() > 0.5) {
        return None;
    }
    Some(
        a.iter()
            .zip(b)
            .enumerate()
            .map(|(i, (&x, &y))| {
                let t = i as f32 / (a.len() - 1) as f32;
                (1.0 - t) * x + t * y
            })
            .collect(),
    )
}
// ANCHOR_END: resume
