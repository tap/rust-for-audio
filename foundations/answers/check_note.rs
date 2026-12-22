#[test]
fn release_only_current_key() {
    let mut gate = Gate {
        key: 0,
        open: false,
    };
    gate.apply(Event::Off(63));
    assert!(!gate.open);
    gate.apply(Event::On(63));
    gate.apply(Event::On(64));
    gate.apply(Event::Off(63));
    assert_eq!(gate.sample(Wave::Square, 0.25), 0.25);
    gate.apply(Event::Off(64));
    assert_eq!(gate.sample(Wave::Square, 0.5), 0.0);
    gate.apply(Event::Off(63));
    assert!(!gate.open);
}
