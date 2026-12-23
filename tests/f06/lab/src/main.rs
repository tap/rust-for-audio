#![forbid(unsafe_code)]
// Separate pacing experiment. The device output is always silence.
use std::{
    hint::black_box,
    process::ExitCode,
    sync::{
        Arc,
        atomic::{AtomicBool, AtomicU64, AtomicUsize, Ordering},
    },
    time::Instant,
};

include!(concat!(env!("OUT_DIR"), "/work.rs"));

#[derive(Default)]
struct Row {
    ns: AtomicU64,
    interval_ns: AtomicU64,
    applied: AtomicUsize,
    pending: AtomicUsize,
    completed: AtomicBool,
}

struct Log {
    rows: Vec<Row>,
    recorded: AtomicUsize,
    fault: AtomicBool,
}

impl Log {
    fn new() -> Arc<Self> {
        Arc::new(Self {
            rows: (0..CALLS).map(|_| Row::default()).collect(),
            recorded: AtomicUsize::new(0),
            fault: AtomicBool::new(false),
        })
    }

    fn failed(&self) -> bool {
        self.fault.load(Ordering::Acquire)
    }

    #[cfg(any(feature = "device", test))]
    fn finish_poll(&self, deadline: Instant) {
        if self.count() != CALLS || Instant::now() >= deadline {
            self.fault.store(true, Ordering::Release);
        }
    }

    fn count(&self) -> usize {
        self.recorded.load(Ordering::Acquire)
    }
}

struct Engine {
    state: State,
    previous_start: Option<Instant>,
    events: Vec<Event>,
    log: Arc<Log>,
}

impl Engine {
    fn new(log: Arc<Log>) -> Self {
        let events: Vec<_> = (0..=CALLS * CAP)
            .map(|i| Event {
                frame: (i * FRAMES / CAP + 1) as u64,
                sequence: i as u64,
                epoch: 1,
                gain: if i % 2 == 0 { 0.25 } else { 1.0 },
            })
            .collect();
        assert!(ordered(&events));
        Self {
            state: RESET,
            previous_start: None,
            events,
            log,
        }
    }

    fn tick(&mut self, out: &mut [f32]) {
        let start = Instant::now();
        out.fill(0.);
        if out.len() != FRAMES {
            self.log.fault.store(true, Ordering::Release);
            return;
        }
        let i = self.log.count();
        if i >= CALLS || self.log.failed() {
            return;
        }
        let slots = Slots {
            retirement: i % 4 != 1,
            reply: i % 4 != 3,
        };
        let mut block = [if i % 2 == 0 { 0.25 } else { -0.25 }; FRAMES];
        // Expose the eight current events and one look-ahead head.
        let mut events = &self.events[i * CAP..=i * CAP + CAP];
        let service = callback(
            &mut self.state,
            (i * FRAMES) as u64,
            black_box(&mut block),
            &mut events,
            black_box(slots),
        );
        black_box((&block, &self.state, &service));
        let row = &self.log.rows[i];
        // Reuse the work timer's entry reading. Row zero has no predecessor.
        let interval = self.previous_start.replace(start).map_or(0, |previous| {
            start.duration_since(previous).as_nanos() as u64
        });
        row.interval_ns.store(interval, Ordering::Relaxed);
        row.applied.store(service.applied, Ordering::Relaxed);
        row.pending.store(events.len(), Ordering::Relaxed);
        row.completed.store(service.completed, Ordering::Relaxed);
        let ns = start.elapsed().as_nanos() as u64;
        row.ns.store(ns, Ordering::Relaxed);
        if ns == 0
            || service.inspected != CAP
            || service.applied != CAP
            || events.len() != 1
            || service.completed != (i % 2 == 0)
            || !(service.peak > 0. && service.peak <= 0.25)
        {
            self.log.fault.store(true, Ordering::Release);
        }
        self.log.recorded.store(i + 1, Ordering::Release);
    }
}

#[cfg(feature = "device")]
fn capture(log: Arc<Log>) -> Result<(), Box<dyn std::error::Error>> {
    use cpal::traits::{DeviceTrait, HostTrait, StreamTrait};
    use std::time::Duration;

    if std::env::var("F06_ARM").as_deref() != Ok("isolated-silent-output") {
        return Err("device mode requires lab approval".into());
    }
    let requested = std::env::var("F06_DEVICE")?;
    if requested.trim().is_empty() {
        return Err("missing device".into());
    }
    let host = cpal::default_host();
    let mut matches = host
        .output_devices()?
        .filter(|d| d.name().as_ref().ok() == Some(&requested));
    let device = matches.next().ok_or("no such output")?;
    if matches.next().is_some() {
        return Err("ambiguous output".into());
    }
    let mut engine = Engine::new(Arc::clone(&log));
    let errors = Arc::clone(&log);
    let config = cpal::StreamConfig {
        channels: 1,
        sample_rate: cpal::SampleRate(48_000),
        buffer_size: cpal::BufferSize::Fixed(FRAMES as u32),
    };
    let stream = device.build_output_stream(
        &config,
        move |out: &mut [f32], _| engine.tick(out),
        move |_| errors.fault.store(true, Ordering::Release),
        None,
    )?;
    stream.play()?;
    let deadline = Instant::now() + Duration::from_secs(60);
    while log.count() < CALLS && !log.failed() && Instant::now() < deadline {
        std::thread::sleep(Duration::from_millis(5));
    }
    log.finish_poll(deadline);
    drop(stream);
    Ok(())
}

fn main() -> ExitCode {
    let log = Log::new();
    let args: Vec<_> = std::env::args().skip(1).collect();
    let [mode] = args.as_slice() else {
        return ExitCode::FAILURE;
    };
    match mode.as_str() {
        "calibrate" => {
            for _ in 0..1000 {
                let start = Instant::now();
                let ns = start.elapsed().as_nanos();
                println!("{ns}");
            }
            return ExitCode::SUCCESS;
        }
        "rehearse" => {
            let mut engine = Engine::new(Arc::clone(&log));
            for _ in 0..CALLS {
                engine.tick(&mut [0.; FRAMES]);
                if log.failed() {
                    break;
                }
            }
        }
        #[cfg(feature = "device")]
        "capture" => {
            if capture(Arc::clone(&log)).is_err() {
                log.fault.store(true, Ordering::Release);
            }
        }
        _ => return ExitCode::FAILURE,
    }
    let count = log.count();
    println!("mode,start_frame,elapsed_ns,applied,pending,completed,entry_interval_ns");
    for (i, row) in log.rows[..count].iter().enumerate() {
        println!(
            "{mode},{},{},{},{},{},{}",
            i * FRAMES,
            row.ns.load(Ordering::Relaxed),
            row.applied.load(Ordering::Relaxed),
            row.pending.load(Ordering::Relaxed),
            u8::from(row.completed.load(Ordering::Relaxed)),
            row.interval_ns.load(Ordering::Relaxed)
        );
    }
    eprintln!("calls={count} period_ns={PERIOD_NS} limit_ns={LIMIT_NS} live=unqualified");
    if count != CALLS || log.failed() {
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn late_completion_cannot_clear_timeout() {
        let log = Log::new();
        log.recorded.store(CALLS - 1, Ordering::Release);
        log.finish_poll(Instant::now());
        log.recorded.store(CALLS, Ordering::Release);
        assert!(log.failed());
    }

    #[test]
    fn reject_changed_shape_and_silence_after_fault() {
        let log = Log::new();
        let mut e = Engine::new(Arc::clone(&log));
        for size in [128, 64] {
            let mut block = vec![1.; size];
            e.tick(&mut block);
            assert_eq!(block, vec![0.; size]);
            assert!(log.failed());
            assert_eq!(log.count(), 0);
        }
    }

    #[test]
    fn silence_across_both_fades_and_stalls() {
        let log = Log::new();
        let mut e = Engine::new(Arc::clone(&log));
        for i in 0..4 {
            let mut block = [1.; FRAMES];
            let previous = e.previous_start;
            e.tick(&mut block);
            assert_eq!(block, [0.; FRAMES]);
            assert!(!log.failed());
            assert_eq!(log.count(), i + 1);
            assert_eq!(log.rows[i].completed.load(Ordering::Relaxed), i % 2 == 0);
            let interval = log.rows[i].interval_ns.load(Ordering::Relaxed);
            if let Some(start) = previous {
                assert_eq!(
                    interval as u128,
                    (e.previous_start.unwrap() - start).as_nanos()
                );
                assert!(interval >= log.rows[i - 1].ns.load(Ordering::Relaxed));
            } else {
                assert_eq!(i, 0);
                assert_eq!(interval, 0);
            }
        }
    }
}
