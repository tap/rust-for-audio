//! Confined offline F05 traces using the actual F02 owner.
#![forbid(unsafe_code)]

use super::{Owner, cleanup_errors, counts};

#[derive(Default)]
struct Stream {
    active: Option<Owner>,
    pending: Option<Owner>,
}

#[derive(Debug, PartialEq)]
enum Rejection {
    Busy,
    Construction,
    Reset,
}

impl Stream {
    fn render(&mut self, input: [f32; 3]) -> Option<[f32; 3]> {
        let owner = self.active.as_mut()?;
        let mut out = [1.; 3];
        assert!(owner.process(&input, &mut out, false));
        Some(out)
    }

    fn prepare(&mut self, create_fault: i32, reset_fault: bool) -> Result<(), Rejection> {
        if self.pending.is_some() {
            return Err(Rejection::Busy);
        }
        let mut next = Owner::new(create_fault).ok_or(Rejection::Construction)?;
        let mut out = [1.; 2];
        assert!(next.process(&[0.5, -0.25], &mut out, false));
        assert_eq!(out, [0.; 2]);
        // Only the negative build skips reset. It must fail on the first tail.
        if !cfg!(retain_history) && !next.reset(reset_fault) {
            return Err(Rejection::Reset);
        }
        self.pending = Some(next);
        Ok(())
    }

    fn stop(&mut self) {
        drop(self.active.take());
    }

    fn start(&mut self) {
        assert!(self.active.is_none());
        self.active = Some(self.pending.take().unwrap());
    }

    fn cancel(&mut self) {
        drop(self.pending.take());
    }

    fn shutdown(&mut self) {
        self.stop();
        self.cancel();
    }
}

pub(super) fn run() {
    let [created, destroyed, calls] = counts();
    let errors = cleanup_errors();
    let check = |built, dropped, processed| {
        assert_eq!(
            counts(),
            [created + built, destroyed + dropped, calls + processed]
        );
    };
    let mut stream = Stream {
        active: Some(Owner::new(0).unwrap()),
        ..Stream::default()
    };
    let silence = [0.; 3];
    let untouched = stream.render(silence).unwrap();
    assert_eq!(untouched, silence);
    // Leave a distinct history in the outgoing owner.
    assert_eq!(stream.render([0., 0.75, -0.5]), Some(silence));
    stream.prepare(0, false).unwrap();
    check(2, 0, 3);
    stream.stop();
    assert_eq!(stream.render(silence), None);
    check(2, 1, 3);
    stream.start();
    let restarted = stream.render(silence).unwrap();
    assert_eq!(restarted, untouched);
    check(2, 1, 4);

    // A failed or cancelled replacement must leave both delayed tags intact.
    let prime = [0., 0.5, -0.75];
    let tail = Some([0.25, -0.375, 0.]);
    assert_eq!(stream.render(prime), Some(silence));
    stream.prepare(0, false).unwrap();
    check(3, 1, 6);
    stream.cancel();
    check(3, 2, 6);
    assert_eq!(stream.render(silence), tail);

    assert_eq!(stream.render(prime), Some(silence));
    assert_eq!(stream.prepare(2, false), Err(Rejection::Construction));
    check(4, 3, 8);
    assert_eq!(stream.render(silence), tail);

    assert_eq!(stream.render(prime), Some(silence));
    assert_eq!(stream.prepare(0, true), Err(Rejection::Reset));
    check(5, 4, 11);
    assert_eq!(stream.render(silence), tail);

    stream.prepare(0, false).unwrap();
    assert_eq!(stream.prepare(0, false), Err(Rejection::Busy));
    check(6, 4, 13);
    stream.shutdown();
    check(6, 6, 13);
    assert!(stream.pending.is_none());
    assert_eq!(stream.render(prime), None);
    stream.shutdown();
    check(6, 6, 13);
    assert_eq!(cleanup_errors(), errors);
    println!("Confined restart passed with 6 initializations, 6 drops and 13 calls");
}
