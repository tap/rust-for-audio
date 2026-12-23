//! Tests of target evidence, strict arithmetic and publication.
use super::{language::*, machine::*, studio::*};

fn run(text: &str) -> Machine {
    Machine::start(Plan::lower(&Checked::read(text).unwrap()))
}

// ANCHOR: evidence
fn frontend(bytes: [usize; 2]) -> bool {
    bytes[0] <= 128 && bytes[1] <= 256 && bytes[0] + bytes[1] <= 368
}
#[test]
fn iv_17_inputs() {
    for n in [[88, 237], [128, 237], [88, 256], [120, 248]] {
        assert!(frontend(n));
    }
    for n in [[129, 237], [88, 257], [120, 249], [usize::MAX, 237]] {
        assert!(!frontend(n));
    }
}

#[test]
fn iv_18_fusion() {
    let x = f32::from_bits(1);
    let mut strict = run("(gain(4)|gain(8))");
    assert_eq!(strict.tick(x).to_bits(), 0);
    assert_eq!(strict.replaced, 0);

    let mut ordered = run("(gain(3)|gain(5))");
    assert_eq!(ordered.tick(1.0), 15.0 / 64.0);
    let mut witness = None;
    for i in 1..64 {
        let v = f32::from_bits(i);
        let separate = ordered.tick(v).to_bits();
        let combined = (v * (15.0 / 64.0)).to_bits();
        if separate != combined {
            witness = Some((i, separate, combined));
            break;
        }
    }
    assert_eq!(ordered.replaced, 0);
    assert_eq!(witness, Some((2, 1, 0)));
    println!("first differing input, ordered and combined in subnormal units: {witness:?}");
}

#[test]
fn iv_19_lanes() {
    for n in [1, 7, 8, 9, 15, 16, 17, 127, 128] {
        let x: Vec<_> = (0..n).map(|i| (i as f32 - 64.) / 128.).collect();
        let mut y = vec![0.0; n];
        assert!(fixed::block(&x, &mut y, -0.5));
        for (&v, &w) in x.iter().zip(&y) {
            assert_eq!(fixed::scale(v, -0.5).to_bits(), w.to_bits());
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Step {
    Target,
    Provenance,
    Binding,
    Finalization,
    Review,
}
fn first_denial(triple: &str, headers: bool, imports: usize, ready: bool) -> Step {
    if triple != "x86_64-unknown-linux-gnu" {
        Step::Target
    } else if !headers {
        Step::Provenance
    } else if imports != 0 {
        Step::Binding
    } else if !ready {
        Step::Finalization
    } else {
        Step::Review
    }
}
#[test]
fn iv_20_target() {
    assert_eq!(
        first_denial("aarch64-unknown-linux-gnu", true, 0, true),
        Step::Target
    );
    assert_eq!(
        first_denial("x86_64-unknown-linux-gnu", true, 0, true),
        Step::Review
    );
}
#[test]
fn iv_21_ready() {
    let triple = "x86_64-unknown-linux-gnu";
    assert_eq!(first_denial(triple, true, 1, true), Step::Binding);
    assert_eq!(first_denial(triple, true, 0, false), Step::Finalization);
}

#[test]
fn iv_22_cost() {
    use std::{hint::black_box, time::Instant};
    let mut output = [0.0; 128];
    let mut totals = Vec::new();
    for _ in 0..17 {
        let start = Instant::now();
        for _ in 0..256 {
            assert!(fixed::block(
                black_box(&[0.5; 128]),
                black_box(&mut output),
                0.5
            ));
            black_box(&output);
        }
        totals.push(start.elapsed().as_nanos());
        assert_eq!(output, [0.25; 128]);
    }
    totals.sort();
    println!("256 blocks, median {} ns, max {} ns", totals[8], totals[16]);
}
// ANCHOR_END: evidence

// ANCHOR: contract
fn extent(offset: usize, frames: usize, allocation: usize) -> Option<std::ops::Range<usize>> {
    let end = offset.checked_add(frames.checked_mul(4)?)?;
    (offset.is_multiple_of(4) && frames <= 128 && end <= allocation).then_some(offset..end)
}

#[test]
fn iv_23_extent() {
    assert_eq!(extent(4, 2, 12), Some(4..12));
    for (offset, n) in [(2, 1), (4, 3), (0, usize::MAX), (usize::MAX - 3, 1)] {
        assert_eq!(extent(offset, n, 12), None);
    }
    let a = extent(0, 2, 12).unwrap();
    let b = extent(4, 2, 12).unwrap();
    assert!(a.start < b.end && b.start < a.end);
}
#[test]
fn iv_24_disposable() {
    let p = Plan::lower(&Checked::read("delay(1)").unwrap());
    let mut probe = Machine::start(p.clone());
    probe.tick(0.5);
    assert_eq!(Machine::start(p).tick(0.), 0.);
    assert_eq!(probe.tick(0.), 0.5);
}
#[test]
fn iv_25_control() {
    let mut after = run("delay(1)");
    let mut before = run("delay(1)");
    let gains = [0.5, 1.0];
    let mut outputs = Vec::new();
    for gain in gains {
        outputs.push((before.tick(0.5 * gain), after.tick(0.5) * gain));
    }
    assert_eq!(outputs, [(0., 0.), (0.25, 0.5)]);
}
// ANCHOR_END: contract

// ANCHOR: handoff
fn offer(s: &mut Studio, text: &str) {
    let reply = s.request(text).unwrap().prepare();
    assert_eq!(s.complete(reply), Status::Prepared);
}
#[test]
fn iv_26_supersede() {
    let mut s = Studio::default();
    let first = s.request("gain(2)").unwrap();
    let worker = std::thread::spawn(move || first.prepare());
    offer(&mut s, "gain(4)");
    assert_eq!(s.complete(worker.join().unwrap()), Status::Stale);
    assert_eq!(s.boundary(), Status::Installed(2));
    assert_eq!(s.tick(1.), Some(0.5));
}
#[test]
fn iv_27_retire() {
    let mut s = Studio::default();
    for id in 1..=2 {
        offer(&mut s, "gain(4)");
        assert_eq!(s.boundary(), Status::Installed(id));
    }
    offer(&mut s, "gain(8)");
    assert_eq!(s.boundary(), Status::Full);
    assert_eq!(s.tick(1.), Some(0.5));
    assert_eq!(s.reclaim(), Some(1));
    assert_eq!(s.boundary(), Status::Installed(3));
    assert_eq!(s.reclaim(), Some(2));
    assert_eq!(s.reclaim(), None);
}
#[test]
fn iv_28_epoch() {
    let mut old = Studio::default();
    let stale = old.request("gain(8)").unwrap().prepare();
    let mut fresh = Studio::default();
    offer(&mut fresh, "delay(1)");
    assert_eq!(fresh.complete(stale), Status::Stale);
    assert_eq!(fresh.tick(1.), None);
    assert_eq!(fresh.boundary(), Status::Installed(1));
    assert_eq!(fresh.tick(1.), Some(0.));
    offer(&mut fresh, "gain(4)");
    let invalid = fresh.request("gain(9)").unwrap().prepare();
    assert_eq!(
        fresh.complete(invalid),
        Status::Error(Fault(0, "parameter range"))
    );
    assert_eq!(fresh.boundary(), Status::NoCandidate);
    assert_eq!(fresh.tick(0.), Some(1.));
}
#[test]
fn iv_29_migrate() {
    let mut old = run("delay(2)");
    old.tick(0.5);
    let mut next = run("delay(2)");
    assert!(!resume_same_session(&mut next, &old, false));
    assert!(!resume_same_session(&mut run("delay(1)"), &old, true));
    assert!(resume_same_session(&mut next, &old, true));
    assert_eq!(next.render(&[0., 0.]), [0., 0.5]);
    assert_eq!(old.render(&[0., 0.]), [0., 0.5]);
}
#[test]
fn iv_30_budget() {
    let a = [0.5; 3];
    let b = [-0.5; 3];
    let mut active = run("delay(1)");
    active.tick(0.25);
    assert_eq!(fade(&a, &b, [2, 2], [4, 3, 1], 7), None);
    assert_eq!(active.tick(0.), 0.25);
    assert_eq!(fade(&a, &b, [1, 2], [4, 3, 1], 8), None);
    assert_eq!(fade(&a, &b, [2, 2], [u32::MAX, 1, 0], u32::MAX), None);
    assert_eq!(
        fade(&a, &b, [2, 2], [4, 3, 1], 8),
        Some(vec![0.5, 0., -0.5])
    );
}
// ANCHOR_END: handoff

// ANCHOR: capstone
#[test]
fn iv_31_identity() {
    use std::collections::HashMap;
    let version = 1u32;
    let cache = HashMap::from([(("delay(1)", version), run("delay(1)").plan)]);
    let p = cache.get(&("delay(1)", 1)).unwrap();
    let mut a = Machine::start(p.clone());
    a.tick(0.5);
    assert_eq!(Machine::start(p.clone()).tick(0.), 0.);
    assert!(!cache.contains_key(&("delay(1)", 2)));
    assert!(!cache.contains_key(&("delay(2)", 1)));
}
#[test]
fn iv_32_threshold() {
    let saves = |blocks: u64| blocks.checked_mul(3).is_some_and(|saving| saving > 300);
    assert!(!saves(100));
    assert!(saves(101));
    assert!(!saves(u64::MAX));
}
#[test]
fn iv_33_review() {
    let triple = "x86_64-unknown-linux-gnu";
    assert_eq!(first_denial(triple, false, 0, true), Step::Provenance);
    assert_eq!(first_denial(triple, true, 0, true), Step::Review);
    assert!(Checked::read("gain(4);").is_err());
}
#[test]
fn iv_34_recovery() {
    let mut s = Studio::default();
    let bad = s.request("delay(0)").unwrap().prepare();
    assert!(matches!(s.complete(bad), Status::Error(_)));
    assert_eq!(s.tick(0.5), None);
    offer(&mut s, "(gain(4)|delay(2))");
    assert_eq!(s.boundary(), Status::Installed(2));
    let mut y = vec![s.tick(0.5).unwrap()];
    let bad = s.request("(gain(3)|delay(9))").unwrap().prepare();
    assert!(matches!(s.complete(bad), Status::Error(_)));
    assert_eq!(s.boundary(), Status::NoCandidate);
    assert_eq!(s.active(), Some(2));
    y.extend([-0.25, 0., 0.].map(|x| s.tick(x).unwrap()));
    assert_eq!(y, [0., 0., 0.25, -0.125]);
    assert_eq!(y, run("(gain(4)|delay(2))").render(&[0.5, -0.25, 0., 0.]));
    println!("bytecode generation 2 continues: {y:?}");
    // Leave a fresh quarter in the old ring to expose unwanted state transfer.
    assert_eq!(s.tick(0.5), Some(0.));
    offer(&mut s, "(gain(2)|delay(2))");
    assert_eq!(s.boundary(), Status::Installed(4));
    assert_eq!(s.active(), Some(4));
    assert_eq!(s.reclaim(), Some(2));
    let z = [0.5, -0.25, 0., 0.].map(|x| s.tick(x).unwrap());
    assert_eq!(z, [0., 0., 0.125, -0.0625]);
    println!("bytecode generation 4, reset: {z:?}");
}
// ANCHOR_END: capstone
