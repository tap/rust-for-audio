// Appended to budget.rs in a fresh build directory.
pub(super) fn probe() -> ExitCode {
    use super::{Counts, observe};

    assert_eq!((FRAMES, CAP, CALLS), (64, 8, 20_000));
    let stream: Vec<_> = (0..=CALLS * CAP)
        .map(|i| Event {
            frame: (8 * i + 1) as u64,
            sequence: i as u64,
            epoch: 1,
            gain: if i % 2 == 0 { 0.25 } else { 1.0 },
        })
        .collect();
    assert!(ordered(&stream));
    let mut events = stream.as_slice();
    let mut state = RESET;
    let mut visits = [0; 4];
    let paths = ["down", "retirement_full", "up", "reply_full"];
    for i in 0..CALLS {
        let path = i % 4;
        let slots = Slots {
            retirement: path != 1,
            reply: path != 3,
        };
        let start = (i * FRAMES) as u64;
        let mut block = [if i % 2 == 0 { 0.25 } else { -0.25 }; FRAMES];
        let (service, counts) = observe(|| {
            let service = callback(
                &mut state,
                start,
                black_box(&mut block),
                &mut events,
                black_box(slots),
            );
            black_box((&block, &state, service.peak, &service));
            service
        });
        if counts != Counts::default() {
            eprintln!("reject index={i} path={} {counts:?}", paths[path]);
            return ExitCode::from(2);
        }
        assert_eq!((service.inspected, service.applied), (8, 8));
        assert_eq!(service.completed, path == 0 || path == 2);
        assert_eq!(state.scale, if path < 2 { 0.5 } else { 1.0 });
        assert!(service.peak > 0.0 && service.peak <= 0.25);
        if visits[path] == 0 {
            println!("first index={i} path={} {counts:?}", paths[path]);
        }
        visits[path] += 1;
    }
    assert_eq!(visits, [5000; 4]);
    assert_eq!(events.len(), 1);
    println!("clean calls={CALLS} paths={visits:?} live=unqualified");
    ExitCode::SUCCESS
}
