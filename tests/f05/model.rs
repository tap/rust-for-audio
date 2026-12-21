//! Sequential test model. A method is one indivisible scheduler action.
#![forbid(unsafe_code)]

use std::cell::RefCell;
use std::rc::Rc;

mod traces;

type Revision = (u8, u8); // stream epoch, request within stream
const COUNT: usize = 4;
const BYTES: usize = 100;

#[derive(Clone, Copy, Debug, PartialEq)]
enum Preparation {
    ResetAfterProbe,
    LeakProbe,
    Fail,
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Transition {
    Reset,
    Migrate,
    Fade,
}

#[derive(Debug, PartialEq)]
enum Reply {
    Installed(Revision),
    Stale(Revision),
    Incompatible(Revision),
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Failure {
    Validation,
    Preparation,
    Count,
    Bytes,
    Closed,
    Exhausted,
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Rejection {
    Request(Revision, Failure),
    RevisionExhausted, // no ID to assign, and no earlier job to blame
}

// Each component reports its actual Rust destruction. Only worker cleanup may
// append to this log. No code is loaded or unloaded by this experiment.
type Log = Rc<RefCell<Vec<(Revision, &'static str)>>>;

struct Token(Revision, &'static str, Log);

impl Drop for Token {
    fn drop(&mut self) {
        self.2.borrow_mut().push((self.0, self.1));
    }
}

struct Owner {
    id: Revision,
    bytes: usize,
    transition: Transition,
    gain: f32,
    delay: [f32; 2],
    _state: Token,
    _workspace: Token,
    _finalizer: Token,
    _binding: Token,
    _code: Token,
}

impl Owner {
    fn tick(&mut self, input: f32) -> f32 {
        let [out, next] = self.delay;
        self.delay = [next, input];
        out * self.gain
    }
}

#[derive(Default)]
struct Model {
    epoch: u8,
    revision: u8,
    desired: Option<Revision>,
    failure: Option<Rejection>,
    closed: bool,
    in_call: bool,
    building: Vec<Owner>,
    pending: Option<Owner>,
    active: Option<Owner>,
    fading_in: Option<Owner>,
    ack: Option<Reply>,
    retired: Option<Owner>,
    retained: Vec<Owner>,
    log: Log,
    admitted: Vec<Revision>, // test oracle only
}

impl Model {
    // Charge every owner, including unfinished jobs and stalled returns.
    fn usage(&self) -> (usize, usize) {
        self.building
            .iter()
            .chain(&self.pending)
            .chain(&self.active)
            .chain(&self.fading_in)
            .chain(&self.retired)
            .chain(&self.retained)
            .fold((0, 0), |(n, b), owner| (n + 1, b + owner.bytes))
    }

    fn request(
        &mut self,
        gain: f32,
        bytes: usize,
        transition: Transition,
    ) -> Result<Revision, Failure> {
        if self.closed {
            return Err(Failure::Closed);
        }
        let Some(next) = self.revision.checked_add(1) else {
            self.desired = None;
            self.failure = Some(Rejection::RevisionExhausted);
            return Err(Failure::Exhausted);
        };
        self.revision = next;
        let id = (self.epoch, self.revision);
        self.desired = Some(id);
        self.failure = None;
        let (count, used) = self.usage();
        let error = if !(0.0..=1.0).contains(&gain) || bytes == 0 {
            Some(Failure::Validation)
        } else if count >= COUNT {
            Some(Failure::Count)
        } else if bytes > BYTES - used {
            Some(Failure::Bytes)
        } else {
            None
        };
        if let Some(error) = error {
            self.failure = Some(Rejection::Request(id, error));
            return Err(error);
        }
        let token = |name| Token(id, name, self.log.clone());
        self.building.push(Owner {
            id,
            bytes,
            transition,
            gain,
            delay: [0.0; 2],
            _state: token("state"),
            _workspace: token("workspace"),
            _finalizer: token("finalizer"),
            _binding: token("binding"),
            _code: token("code"),
        });
        self.admitted.push(id);
        Ok(id)
    }

    fn destroy(&self, owner: Owner) {
        let start = self.log.borrow().len();
        let id = owner.id;
        drop(owner);
        assert_eq!(
            &self.log.borrow()[start..],
            &["state", "workspace", "finalizer", "binding", "code"].map(|name| (id, name))
        );
    }

    // Worker completion. A busy publication slot leaves the job with its worker.
    fn finish(&mut self, id: Revision, result: Preparation) -> bool {
        let Some(index) = self.building.iter().position(|o| o.id == id) else {
            return false; // duplicate completion or a job joined during shutdown
        };
        let current = !self.closed && self.desired == Some(id);
        let success = result != Preparation::Fail;
        if current && success && self.pending.is_some() {
            return false;
        }
        let mut owner = self.building.swap_remove(index);
        if !current || !success {
            if current {
                self.failure = Some(Rejection::Request(id, Failure::Preparation));
            }
            self.destroy(owner);
        } else {
            owner.tick(0.5);
            owner.tick(-0.25);
            if result == Preparation::ResetAfterProbe {
                owner.delay = [0.0; 2];
            }
            self.pending = Some(owner);
        }
        true
    }

    fn enter(&mut self) -> bool {
        if self.closed || self.in_call {
            return false;
        }
        self.in_call = true;
        true
    }

    // Single producer of both replies. Keep both slots reserved during a fade.
    fn boundary(&mut self, input: f32) -> Option<f32> {
        if let Some(mut new) = self.fading_in.take() {
            let output = new.tick(input);
            self.ack = Some(Reply::Installed(new.id));
            self.retired = self.active.replace(new);
            return Some(output);
        }
        if !self.closed
            && self.ack.is_none()
            && self.retired.is_none()
            && let Some(mut new) = self.pending.take()
        {
            let id = new.id;
            if id.0 != self.epoch || Some(id) != self.desired {
                self.ack = Some(Reply::Stale(id));
                self.retired = Some(new);
            } else if new.transition == Transition::Migrate
                && self.active.as_ref().is_none_or(|a| a.gain != new.gain)
            {
                self.ack = Some(Reply::Incompatible(id));
                self.retired = Some(new);
            } else {
                if let Some(old) = &mut self.active {
                    match new.transition {
                        Transition::Migrate => new.delay = old.delay,
                        Transition::Fade => {
                            let output = 0.5 * old.tick(input) + 0.5 * new.tick(input);
                            self.fading_in = Some(new);
                            return Some(output);
                        }
                        Transition::Reset => {}
                    }
                }
                self.ack = Some(Reply::Installed(id));
                self.retired = self.active.replace(new);
            }
        }
        self.active.as_mut().map(|a| a.tick(input))
    }

    fn leave(&mut self, input: f32) -> Option<f32> {
        assert!(self.in_call);
        let before = self.log.borrow().len();
        let output = self.boundary(input);
        assert_eq!(self.log.borrow().len(), before, "callback destruction");
        self.in_call = false;
        output
    }

    fn block(&mut self, input: f32) -> Option<f32> {
        assert!(self.enter());
        self.leave(input)
    }

    fn collect(&mut self, retain: bool) {
        if let Some(owner) = self.retired.take() {
            if retain {
                self.retained.push(owner);
            } else {
                self.destroy(owner);
            }
        }
    }

    fn stop(&mut self) -> bool {
        self.closed = true;
        self.desired = None;
        if self.in_call {
            return false;
        }
        // Model worker join by taking back every unfinished job.
        let mut owners = std::mem::take(&mut self.building);
        owners.append(&mut self.retained);
        owners.extend(self.pending.take());
        owners.extend(self.active.take());
        owners.extend(self.fading_in.take());
        owners.extend(self.retired.take());
        self.ack = None;
        for owner in owners {
            self.destroy(owner);
        }
        assert_eq!(self.usage(), (0, 0));
        let log = self.log.borrow();
        assert_eq!(log.len(), 5 * self.admitted.len());
        let mut destroyed: Vec<_> = log.chunks_exact(5).map(|record| record[0].0).collect();
        destroyed.sort_unstable();
        assert_eq!(destroyed, self.admitted);
        true
    }

    fn restart(&mut self) -> Result<(), Failure> {
        assert!(self.stop());
        self.epoch = self.epoch.checked_add(1).ok_or(Failure::Exhausted)?;
        self.closed = false;
        self.revision = 0;
        self.failure = None;
        Ok(())
    }
}
