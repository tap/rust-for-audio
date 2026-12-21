use super::*;

const OPEN: Slots = Slots {
    retirement: true,
    reply: true,
};
const FULL: Slots = Slots {
    retirement: false,
    reply: true,
};

fn at(frame: u64, sequence: u64, gain: f32) -> Event {
    Event {
        frame,
        sequence,
        gain,
        epoch: 1,
    }
}

#[test]
fn event_order_and_half_open_boundary() {
    let mut list = [at(63, 0, 0.5), at(63, 1, 0.0), at(64, 2, 1.0)];
    assert!(ordered(&list));
    let mut events = list.as_slice();
    let mut state = RESET;
    let mut block = [0.25; FRAMES];
    let s = callback(&mut state, 0, &mut block, &mut events, FULL);
    assert_eq!(
        (s.inspected, s.applied, s.future, events.len()),
        (3, 2, 1, 1)
    );
    // Last target wins before smoothing, with no gain change at frame 62.
    assert_eq!((block[0], block[62], block[63]), (0.0, 0.25, 0.125));
    callback(&mut state, 64, &mut block, &mut events, FULL);
    assert_eq!(block[0], 0.1875);
    assert!(events.is_empty());
    list.swap(0, 1);
    assert!(!ordered(&list));
    list[0] = list[1];
    assert!(!ordered(&list));
    assert!(!ordered(&[at(0, 0, f32::NAN)]));
}

#[test]
fn rejects_consume_credits_and_excess_becomes_late() {
    let mut list: Vec<_> = (0..CAP as u64).map(|i| at(1, i, 0.0)).collect();
    list[0].epoch = 0;
    list.push(at(64, 0, 0.0));
    assert!(ordered(&list));
    let mut events = list.as_slice();
    let mut state = RESET;
    let mut block = [0.25; FRAMES];
    let s = callback(&mut state, 64, &mut block, &mut events, FULL);
    assert_eq!(
        (s.inspected, s.stale, s.late, events.len()),
        (CAP, 1, CAP - 1, 1)
    );
    let s = callback(&mut state, 128, &mut block, &mut events, FULL);
    assert_eq!(
        (s.inspected, s.late, s.applied, state.target),
        (1, 1, 0, 1.0)
    );
}

#[test]
fn no_wait_for_retirement_or_reply_then_migrate_history() {
    let mut state = RESET;
    let mut events = &[][..];
    for i in 0..1024 {
        let slots = if i < 512 {
            FULL
        } else {
            Slots {
                reply: false,
                ..OPEN
            }
        };
        let mut block = [0.25; FRAMES];
        let s = callback(&mut state, i * 64, &mut block, &mut events, slots);
        assert!(!s.completed);
        assert_eq!((s.peak, state.scale, state.delay), (0.25, 1.0, 0.25));
    }
    let mut block = [0.125; FRAMES];
    let s = callback(&mut state, 1024 * 64, &mut block, &mut events, OPEN);
    assert!(s.completed);
    assert_eq!(block[0], 0.25 * 127.0 / 128.0);
    // For constant 1/8 input the downward slope is exactly -1/1024 per frame.
    for (i, &y) in block.iter().enumerate().skip(1) {
        assert_eq!(y, (127 - i) as f32 / 1024.0, "down frame {i}");
    }
    assert_eq!((state.scale, state.delay), (0.5, 0.125));
}

#[test]
fn reverse_fade_with_automation_at_midpoint() {
    let mut state = State {
        scale: 0.5,
        delay: 0.125,
        ..RESET
    };
    let mut block = [0.125; FRAMES];
    let list = [at(31, 0, 0.0), at(32, 1, 0.5)];
    let mut events = list.as_slice();
    let s = callback(&mut state, 0, &mut block, &mut events, OPEN);
    assert!(s.completed && events.is_empty());
    assert_eq!((s.applied, state.scale, state.gain), (2, 1.0, 0.5));
    // At frame 31 smoothing halves the master gain. The next target holds it.
    for (i, &y) in block.iter().enumerate() {
        let denominator = if i < 31 { 1024.0 } else { 2048.0 };
        assert_eq!(y, (65 + i) as f32 / denominator, "up frame {i}");
    }
}

const AT_LIMIT: Trace = Trace {
    frames: 64,
    rate: 48_000,
    calls: 20_000,
    transitions: 10_000,
    max_ns: 666_666,
};

#[test]
fn reject_wrong_or_incomplete_evidence() {
    assert_eq!(AT_LIMIT.screen(), Ok(()));
    for bad in [
        Trace {
            frames: 128,
            ..AT_LIMIT
        },
        Trace {
            rate: 96_000,
            ..AT_LIMIT
        },
    ] {
        assert_eq!(bad.screen(), Err(Rejection::Profile));
    }
    for bad in [
        Trace {
            transitions: 0,
            ..AT_LIMIT
        },
        Trace {
            transitions: 9999,
            ..AT_LIMIT
        },
        Trace {
            calls: 19999,
            ..AT_LIMIT
        },
        Trace {
            max_ns: 0,
            ..AT_LIMIT
        },
    ] {
        assert_eq!(bad.screen(), Err(Rejection::Coverage));
    }
}

// A control-side test double for two requests sharing the same timing policy.
fn request(active: &mut Option<State>, requested: &str, trace: Trace) -> Result<(), String> {
    trace
        .screen()
        .map_err(|why| format!("{requested}: {why:?}"))?;
    *active = Some(RESET);
    Ok(())
}

#[test]
fn rejected_transition_and_fallback_preserve_stop_or_active_continuation() {
    let mut active = None;
    for playing in [false, true] {
        if playing {
            request(&mut active, "A", AT_LIMIT).unwrap();
            let mut impulse = [0.0; FRAMES];
            impulse[63] = 0.25;
            callback(
                active.as_mut().unwrap(),
                0,
                &mut impulse,
                &mut &[][..],
                FULL,
            );
        }
        for name in ["B", "explicit reference"] {
            // Under a full period but above the allowed work window.
            let bad = Trace {
                max_ns: LIMIT_NS + 1,
                ..AT_LIMIT
            };
            assert_eq!(
                request(&mut active, name, bad),
                Err(format!("{name}: Headroom"))
            );
            assert_eq!(active.is_some(), playing);
        }
        if let Some(a) = &mut active {
            let mut output = [0.0; FRAMES];
            callback(a, 64, &mut output, &mut &[][..], FULL);
            assert_eq!(output[0], 0.25);
        }
        // Offline oracle for the requested half-gain unit delay.
        let input = [0.25, -0.5, 0.0];
        let offline: Vec<_> = std::iter::once(0.0)
            .chain(input.map(|x| x * 0.5))
            .take(3)
            .collect();
        assert_eq!(offline, [0.0, 0.125, -0.25]);
    }
}
