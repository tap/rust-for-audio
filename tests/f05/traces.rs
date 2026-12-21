use super::*;
use Preparation::*;
use Transition::*;

impl Model {
    fn prepare(&mut self, gain: f32, transition: Transition) -> Revision {
        let id = self.request(gain, 20, transition).unwrap();
        assert!(self.finish(id, ResetAfterProbe));
        id
    }

    fn playing() -> Self {
        let mut m = Self::default();
        let a = m.prepare(1.0, Reset);
        assert_eq!(m.block(0.25), Some(0.0));
        assert_eq!(m.ack.take(), Some(Reply::Installed(a)));
        m
    }

    fn audible(&self) -> Option<Revision> {
        self.active.as_ref().map(|a| a.id)
    }
}

#[test]
fn reset_matches_untouched_tail_and_detects_leak() {
    fn trace(mode: Preparation) -> [Option<f32>; 3] {
        let mut m = Model::default();
        let id = m.request(1.0, 20, Reset).unwrap();
        assert!(m.finish(id, mode));
        let output = [0.0; 3].map(|x| m.block(x));
        assert_eq!(m.audible(), Some(id));
        assert!(m.stop());
        output
    }
    let mut fresh = Model::default();
    fresh.active = {
        fresh.request(1.0, 20, Reset).unwrap();
        fresh.building.pop()
    };
    let expected = [0.0; 3].map(|x| fresh.block(x));
    assert!(fresh.stop());
    assert_eq!(expected, [Some(0.0); 3]);
    assert_eq!(trace(ResetAfterProbe), expected);
    let contaminated = trace(LeakProbe);
    assert_ne!(contaminated, expected);
    assert_eq!(contaminated, [Some(0.5), Some(-0.25), Some(0.0)]);
}

#[test]
fn migration_preserves_history_or_keeps_the_old_owner() {
    let mut m = Model::playing();
    let mut uninterrupted = Model::playing();
    let b = m.prepare(1.0, Migrate);
    let inputs = [-0.5, 0.0, 0.125];
    let out = inputs.map(|x| m.block(x));
    assert_eq!(out, inputs.map(|x| uninterrupted.block(x)));
    assert_eq!(out, [Some(0.0), Some(0.25), Some(-0.5)]);
    assert_eq!(m.ack.take(), Some(Reply::Installed(b)));
    m.collect(false);
    let c = m.prepare(0.5, Migrate);
    assert_eq!(m.block(0.0), Some(0.0));
    assert_eq!(m.ack.take(), Some(Reply::Incompatible(c)));
    assert_eq!(m.audible(), Some(b));
    assert_eq!(m.block(0.0), Some(0.125));
    assert!(m.stop() && uninterrupted.stop());
}

#[test]
fn cold_and_active_failures_do_not_publish() {
    let mut m = Model::default();
    for playing in [false, true] {
        let a = m.audible();
        assert_eq!(m.request(f32::NAN, 20, Reset), Err(Failure::Validation));
        assert_eq!(
            m.failure,
            Some(Rejection::Request((0, m.revision), Failure::Validation))
        );
        assert_eq!(m.block(0.5), playing.then_some(0.0));
        let b = m.request(0.5, 20, Reset).unwrap();
        assert!(m.finish(b, Fail));
        assert_eq!(m.failure, Some(Rejection::Request(b, Failure::Preparation)));
        assert_eq!(m.block(0.0), playing.then_some(0.25));
        assert_eq!(m.audible(), a);
        if !playing {
            m.prepare(1.0, Reset);
            assert_eq!(m.block(0.25), Some(0.0));
            m.ack = None;
        }
    }
    assert!(m.stop());
}

#[test]
fn delayed_job_cannot_replace_latest_or_overwrite_its_status() {
    for result in [ResetAfterProbe, Fail] {
        let mut m = Model::playing();
        let b = m.request(0.5, 20, Reset).unwrap();
        let c = m.prepare(0.25, Reset);
        assert_eq!(m.block(0.5), Some(0.0));
        assert!(m.finish(b, result));
        assert_eq!(m.block(0.0), Some(0.0));
        assert_eq!(m.block(0.0), Some(0.125));
        assert_eq!(
            (m.desired, m.audible(), m.failure),
            (Some(c), Some(c), None)
        );
        assert!(m.stop());
    }
}

#[test]
fn revision_exhaustion_supersedes_building_and_pending_work() {
    for published in [false, true] {
        let mut m = Model::playing();
        for _ in 0..253 {
            assert_eq!(m.request(f32::NAN, 20, Reset), Err(Failure::Validation));
        }
        let b = m.request(0.5, 20, Reset).unwrap();
        assert_eq!(b, (0, u8::MAX));
        if published {
            assert!(m.finish(b, ResetAfterProbe));
        }
        assert_eq!(m.request(0.25, 20, Reset), Err(Failure::Exhausted));
        if !published {
            assert!(m.finish(b, ResetAfterProbe));
        }
        assert_eq!(m.block(-0.5), Some(0.0));
        assert_eq!(m.audible(), Some((0, 1)));
        assert_eq!(m.block(0.0), Some(0.25));
        assert_eq!(m.block(0.0), Some(-0.5));
        assert_eq!(m.ack, published.then_some(Reply::Stale(b)));
        assert_eq!(m.desired, None);
        assert_eq!(m.failure, Some(Rejection::RevisionExhausted));
        assert_eq!(m.admitted, [(0, 1), b]);
        m.restart().unwrap();
        assert_eq!(m.failure, None);
        assert_eq!(m.prepare(0.25, Reset), (1, 1));
        assert_eq!(m.block(0.0), Some(0.0));
        assert_eq!(m.audible(), Some((1, 1)));
        assert!(m.stop());
    }
}

#[test]
fn recheck_after_publication_and_retry_busy_slot() {
    let mut m = Model::playing();
    let a = m.audible();
    let b = m.prepare(0.5, Reset);
    let c = m.request(0.25, 20, Reset).unwrap();
    assert!(!m.finish(c, ResetAfterProbe));
    assert_eq!(m.block(0.5), Some(0.0));
    assert_eq!(m.ack.take(), Some(Reply::Stale(b)));
    assert_eq!(m.audible(), a);
    m.collect(false);
    assert!(m.finish(c, ResetAfterProbe));
    m.desired = None; // cancel after handoff
    assert_eq!(m.block(0.0), Some(0.25));
    assert_eq!(m.ack.take(), Some(Reply::Stale(c)));
    assert_eq!(m.audible(), a);
    assert!(m.stop());
}

#[test]
fn full_reply_or_retirement_slot_defers_without_losing_ownership() {
    for stall_reply in [false, true] {
        let mut m = Model::playing();
        let b = m.prepare(0.5, Reset);
        assert_eq!(m.block(0.5), Some(0.0));
        if stall_reply {
            m.collect(false);
        } else {
            assert_eq!(m.ack.take(), Some(Reply::Installed(b)));
        }
        let c = m.prepare(0.25, Reset);
        let usage = m.usage();
        for _ in 0..32 {
            m.block(0.25);
            assert_eq!(m.usage(), usage);
            assert_eq!(m.audible(), Some(b));
        }
        assert_eq!(m.block(0.0), Some(0.125));
        if stall_reply {
            assert_eq!(m.ack.take(), Some(Reply::Installed(b)));
        }
        m.collect(false);
        m.block(0.0);
        assert_eq!(m.ack.take(), Some(Reply::Installed(c)));
        assert!(m.stop());
    }
}

#[test]
fn fade_reserves_both_slots_until_last_use_even_with_another_job() {
    let mut m = Model::playing();
    // A would emit 0.5 on the second fade frame. B must emit zero.
    assert_eq!(m.block(0.5), Some(0.0));
    let b = m.prepare(0.5, Fade);
    assert_eq!(m.block(0.5), Some(0.125));
    assert!(m.ack.is_none() && m.retired.is_none());
    m.collect(false);
    assert!(m.log.borrow().is_empty());
    let c = m.prepare(0.25, Reset);
    assert_eq!(m.block(0.0), Some(0.0));
    assert_eq!(m.ack.take(), Some(Reply::Installed(b)));
    assert_eq!(m.retired.as_ref().unwrap().id, (0, 1));
    assert_eq!(m.block(0.0), Some(0.25));
    m.collect(false);
    m.block(0.0);
    assert_eq!(m.audible(), Some(c));
    assert!(m.stop());
}

#[test]
fn retained_owners_count_even_with_empty_queues() {
    let mut m = Model::playing();
    for _ in 1..COUNT {
        let id = m.prepare(0.5, Reset);
        m.block(0.0);
        assert_eq!(m.ack.take(), Some(Reply::Installed(id)));
        m.collect(true);
    }
    assert_eq!(m.usage(), (COUNT, 80));
    for _ in 0..16 {
        assert_eq!(m.request(0.5, 1, Reset), Err(Failure::Count));
    }
    assert_eq!(m.admitted.len(), COUNT);
    assert!(m.log.borrow().is_empty());
    assert!(m.stop());
}

#[test]
fn cap_pressure_during_fade_then_stop_without_another_callback() {
    let mut m = Model::playing();
    m.prepare(0.5, Fade);
    m.block(0.0);
    assert!(m.fading_in.is_some());
    for size in [61, usize::MAX] {
        assert_eq!(m.request(0.5, size, Reset), Err(Failure::Bytes));
    }
    m.prepare(0.25, Reset);
    m.request(0.25, 40, Reset).unwrap();
    assert_eq!(m.usage(), (COUNT, BYTES));
    assert_eq!(m.request(0.5, 1, Reset), Err(Failure::Count));
    assert_eq!(m.admitted.len(), COUNT);
    assert!(m.log.borrow().is_empty());
    assert!(m.stop());
    assert!(!m.enter());
    assert_eq!(m.request(0.5, 1, Reset), Err(Failure::Closed));
    assert!(m.stop());
}

#[test]
fn in_flight_call_must_exit_before_join_and_restart() {
    let mut m = Model::playing();
    let old = m.request(0.5, 20, Reset).unwrap();
    assert!(m.enter());
    assert!(!m.stop());
    assert!(!m.enter());
    assert!(m.log.borrow().is_empty());
    assert_eq!(m.leave(0.0), Some(0.0));
    assert_eq!(m.audible(), Some((0, 1)));
    m.restart().unwrap();
    let new = m.prepare(0.25, Reset);
    assert_eq!(new, (1, 1));
    assert_ne!(old.0, new.0);
    assert!(!m.finish(old, ResetAfterProbe));
    m.block(0.0);
    assert_eq!(m.audible(), Some(new));
    assert!(m.stop());
    m.epoch = u8::MAX;
    assert_eq!(m.restart(), Err(Failure::Exhausted));
    assert!(!m.enter());
}

#[test]
fn all_six_action_schedules_from_a_playing_and_b_building() {
    // Base-six digits enumerate all 46,656 schedules, including repeats and stalls.
    for schedule in 0..6u32.pow(6) {
        let mut m = Model::playing();
        let b = m.request(0.5, 20, Reset).unwrap();
        let mut c = None;
        let mut digits = schedule;
        for _ in 0..6 {
            let previous = m.audible();
            match digits % 6 {
                0 => {
                    m.finish(b, ResetAfterProbe);
                }
                1 if c.is_none() => {
                    c = Some(m.request(0.25, 20, Reset).unwrap());
                }
                2 => {
                    if let Some(id) = c {
                        m.finish(id, ResetAfterProbe);
                    }
                }
                3 => {
                    m.block(0.0);
                }
                4 => m.ack = None,
                5 => m.collect(false),
                _ => {}
            }
            digits /= 6;
            if m.audible() != previous {
                assert_eq!(m.audible(), Some(c.unwrap_or(b)), "schedule {schedule}");
            }
            let expected = m.admitted.len() - m.log.borrow().len() / 5;
            assert_eq!(m.usage(), (expected, expected * 20), "schedule {schedule}");
        }
        assert!(m.stop());
    }
}
