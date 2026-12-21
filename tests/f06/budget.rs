#![forbid(unsafe_code)]

use std::{hint::black_box, process::ExitCode, time::Instant};

const FRAMES: usize = 64;
const CAP: usize = 8;
const CALLS: usize = 20_000;
const PERIOD_NS: u128 = FRAMES as u128 * 1_000_000_000 / 48_000;
const LIMIT_NS: u128 = PERIOD_NS / 2;

#[derive(Clone, Copy)]
struct Event {
    frame: u64,
    sequence: u64,
    epoch: u32,
    gain: f32,
}

// Producer validates a complete, pre-scheduled stream off the callback.
fn ordered(events: &[Event]) -> bool {
    let key = |e: &Event| (e.frame, e.sequence);
    events.windows(2).all(|w| key(&w[0]) < key(&w[1]))
        && events.iter().all(|e| (0.0..=1.0).contains(&e.gain))
}

#[derive(Clone, Copy)]
struct State {
    delay: f32,
    scale: f32,
    gain: f32,
    target: f32,
}

const RESET: State = State {
    delay: 0.0,
    scale: 1.0,
    gain: 1.0,
    target: 1.0,
};

#[derive(Default, Debug, PartialEq)]
struct Service {
    inspected: usize,
    late: usize,
    stale: usize,
    applied: usize,
    future: usize,
    completed: bool,
    peak: f32,
}

// A slot represents capacity already reserved before this boundary.
#[derive(Clone, Copy)]
struct Slots {
    retirement: bool,
    reply: bool,
}

#[inline(never)]
fn callback(
    state: &mut State,
    start: u64,
    block: &mut [f32; FRAMES],
    events: &mut &[Event],
    slots: Slots,
) -> Service {
    let mut report = Service::default();
    let fade = slots.retirement && slots.reply;
    let next_scale = 1.5 - state.scale;
    let mut migrated = state.delay;
    let mut samples = block.iter_mut().enumerate().peekable();
    let mut render = |(i, sample): (usize, &mut f32), target: f32| {
        state.gain += (target - state.gain) * 0.5;
        let old = state.delay * state.scale;
        state.delay = *sample;
        let mixed = if fade {
            let new = migrated * next_scale;
            migrated = *sample;
            let weight = (i + 1) as f32 / FRAMES as f32;
            old * (1.0 - weight) + new * weight
        } else {
            old
        };
        *sample = mixed * state.gain;
        report.peak = report.peak.max(sample.abs());
    };

    // All inspections cost one credit. A future head stays queued.
    for _ in 0..CAP {
        let Some((event, rest)) = events.split_first() else {
            break;
        };
        report.inspected += 1;
        if event.frame >= start + FRAMES as u64 {
            report.future += 1;
            break;
        }
        *events = rest;
        if event.epoch != 1 {
            report.stale += 1;
        } else if event.frame < start {
            report.late += 1;
        } else {
            let offset = (event.frame - start) as usize;
            while let Some(pair) = samples.next_if(|(i, _)| *i < offset) {
                render(pair, state.target);
            }
            state.target = event.gain;
            report.applied += 1;
        }
    }
    for pair in samples {
        render(pair, state.target);
    }
    if fade {
        state.delay = migrated;
        state.scale = next_scale;
        report.completed = true;
    }
    report
}

#[derive(Debug, PartialEq)]
enum Rejection {
    Profile,
    Coverage,
    Headroom,
}

#[derive(Clone, Copy)]
struct Trace {
    frames: usize,
    rate: u32,
    calls: usize,
    transitions: usize,
    max_ns: u128,
}

impl Trace {
    fn screen(self) -> Result<(), Rejection> {
        if self.frames != FRAMES || self.rate != 48_000 {
            return Err(Rejection::Profile);
        }
        if self.calls != CALLS || self.transitions != CALLS / 2 || self.max_ns == 0 {
            return Err(Rejection::Coverage);
        }
        if self.max_ns > LIMIT_NS {
            return Err(Rejection::Headroom);
        }
        Ok(())
    }
}

fn describe(name: &str, times: &mut [u128]) {
    times.sort_unstable();
    let n = times.len();
    println!(
        "{name} n={n} median_ns={} p99_ns={} p999_ns={} max_ns={} excess={} overruns={}",
        times[n / 2 - 1],
        times[n * 99 / 100 - 1],
        times[n * 999 / 1000 - 1],
        times[n - 1],
        times.iter().filter(|&&ns| ns > LIMIT_NS).count(),
        times.iter().filter(|&&ns| ns > PERIOD_NS).count()
    );
}

fn main() -> ExitCode {
    println!(
        "synthetic mono 48000 Hz frames={FRAMES} cap={CAP} period_ns={PERIOD_NS} limit_ns={LIMIT_NS} calls={CALLS} required_fades={}",
        CALLS / 2
    );
    println!("device_underruns=unknown allocation_count=unknown free_count=unknown");
    let mut overhead = [0; 1000];
    for t in &mut overhead {
        *t = Instant::now().elapsed().as_nanos();
    }
    describe("empty_timer", &mut overhead);
    let mut times = Vec::with_capacity(CALLS);
    let mut fades = Vec::with_capacity(CALLS);
    // As soon as one head is removed the next is available, even at the cap.
    let stream: Vec<_> = (0..=CALLS * CAP)
        .map(|i| Event {
            frame: (i * FRAMES / CAP + 1) as u64,
            sequence: i as u64,
            epoch: 1,
            gain: if i % 2 == 0 { 0.25 } else { 1.0 },
        })
        .collect();
    assert!(ordered(&stream));
    let mut events = stream.as_slice();
    let mut state = RESET;
    let mut latest = 0.0;
    let mut counts = Service::default();
    for i in 0..CALLS {
        let start = (i * FRAMES) as u64;
        let slots = Slots {
            retirement: i % 4 != 1,
            reply: i % 4 != 3,
        };
        let mut block = [if i % 2 == 0 { 0.25 } else { -0.25 }; FRAMES];
        let now = Instant::now();
        let service = callback(
            &mut state,
            start,
            black_box(&mut block),
            &mut events,
            black_box(slots),
        );
        latest = service.peak;
        black_box((&block, &state, latest, &service));
        let ns = now.elapsed().as_nanos();
        counts.inspected += service.inspected;
        counts.applied += service.applied;
        counts.stale += service.stale;
        counts.late += service.late;
        counts.future += service.future;
        assert!(ns > 0);
        assert_eq!(service.inspected, CAP);
        assert_eq!(service.applied, CAP);
        assert_eq!(service.completed, i % 2 == 0);
        assert!(latest > 0.0 && latest <= 0.25);
        if service.completed {
            fades.push(ns);
        }
        times.push(ns);
    }
    assert_eq!(events.len(), 1);
    println!(
        "first_ns={} inspected={} applied={} late={} stale={} future={} pending={} retirement_full={} reply_full={} latest_peak={latest}",
        times[0],
        counts.inspected,
        counts.applied,
        counts.late,
        counts.stale,
        counts.future,
        events.len(),
        CALLS / 4,
        CALLS / 4
    );
    describe("callbacks", &mut times);
    describe("completed_fades", &mut fades);
    let trace = Trace {
        frames: FRAMES,
        rate: 48_000,
        calls: times.len(),
        transitions: fades.len(),
        max_ns: times[CALLS - 1],
    };
    let result = trace.screen();
    println!("synthetic_screen={result:?} live=unqualified");
    if result.is_ok() {
        ExitCode::SUCCESS
    } else {
        ExitCode::from(2)
    }
}

#[cfg(test)]
mod checks;
