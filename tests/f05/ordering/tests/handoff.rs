//! One successful replacement path from threaded.rs, with one poll per signal.
//! Delivery flags abstract the two channels. Payloads are safe atomic witnesses.
#![forbid(unsafe_code)]

use loom::sync::Arc;
use loom::sync::atomic::Ordering::{self, Acquire, Relaxed, Release};
use loom::sync::atomic::{AtomicBool, AtomicUsize};
use loom::thread;

#[derive(Default)]
struct Handoff {
    prepared_b: AtomicBool,
    offer: AtomicBool,
    occupied: AtomicBool,
    last_tick_a: AtomicUsize,
    reply: AtomicBool,
    reclaimed_a: AtomicBool,
}

#[derive(Clone, Copy)]
struct Orders {
    publish: Ordering,
    take: Ordering,
    retire: Ordering,
    collect: Ordering,
    restore: Ordering,
    reserve: Ordering,
}

const BASELINE: Orders = Orders {
    publish: Release,
    take: Acquire,
    retire: Release,
    collect: Acquire,
    restore: Release,
    reserve: Acquire,
};

#[derive(Default, Debug)]
struct Counts {
    trials: usize,
    installed: usize,
    collected: usize,
    credit_seen: usize,
}

fn check(order: Orders) {
    // Outside the protocol. Count observations only after both threads finish.
    let counts = std::sync::Arc::new(std::sync::Mutex::new(Counts::default()));
    let report = counts.clone();
    loom::model(move || {
        let worker = Arc::new(Handoff::default());
        let boundary = worker.clone();
        let tick = thread::spawn(move || {
            // A is already active. Its final use precedes the swap to B.
            boundary.last_tick_a.store(1, Relaxed);
            if boundary.occupied.load(order.reserve) || !boundary.offer.load(order.take) {
                return (false, false);
            }
            boundary.occupied.store(true, Relaxed);
            assert!(
                boundary.prepared_b.load(Relaxed),
                "B visible before preparation"
            );
            boundary.reply.store(true, order.retire);

            // Next boundary. A full reply slot must defer another install.
            let credit = !boundary.occupied.load(order.reserve);
            if credit {
                assert!(
                    boundary.reclaimed_a.load(Relaxed),
                    "credit visible before cleanup"
                );
            }
            (true, credit)
        });

        worker.prepared_b.store(true, Relaxed);
        worker.offer.store(true, order.publish);
        let collected = worker.reply.load(order.collect);
        if collected {
            assert_eq!(
                worker.last_tick_a.load(Relaxed),
                1,
                "A returned before final tick"
            );
            worker.reclaimed_a.store(true, Relaxed);
            worker.occupied.store(false, order.restore);
        }

        let (installed, credit) = tick.join().unwrap();
        assert!(!credit || collected);
        assert!(!collected || installed);
        let mut counts = report.lock().unwrap();
        counts.trials += 1;
        counts.installed += usize::from(installed);
        counts.collected += usize::from(collected);
        counts.credit_seen += usize::from(credit);
    });

    let counts = counts.lock().unwrap();
    println!("{counts:?}");
    // Reject vacuous successes. Cover a missed offer, a pending reply,
    // collection without observed credit and a complete round trip.
    assert!(counts.trials > counts.installed);
    assert!(counts.installed > counts.collected);
    assert!(counts.collected > counts.credit_seen);
    assert!(counts.credit_seen > 0);
}

#[test]
fn publication_retirement_and_credit() {
    check(BASELINE);
}

#[test]
#[should_panic(expected = "B visible before preparation")]
fn relaxed_publish() {
    check(Orders {
        publish: Relaxed,
        ..BASELINE
    });
}

#[test]
#[should_panic(expected = "B visible before preparation")]
fn relaxed_take() {
    check(Orders {
        take: Relaxed,
        ..BASELINE
    });
}

#[test]
#[should_panic(expected = "A returned before final tick")]
fn relaxed_retire() {
    check(Orders {
        retire: Relaxed,
        ..BASELINE
    });
}

#[test]
#[should_panic(expected = "A returned before final tick")]
fn relaxed_collect() {
    check(Orders {
        collect: Relaxed,
        ..BASELINE
    });
}

#[test]
#[should_panic(expected = "credit visible before cleanup")]
fn relaxed_restore() {
    check(Orders {
        restore: Relaxed,
        ..BASELINE
    });
}

#[test]
#[should_panic(expected = "credit visible before cleanup")]
fn relaxed_reserve() {
    check(Orders {
        reserve: Relaxed,
        ..BASELINE
    });
}
