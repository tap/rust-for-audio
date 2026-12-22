#[test]
fn clear_one() {
    let mut a = Pole::default();
    let mut b = Pole::default();
    assert_eq!(a.tick(-0.5), -0.125);
    assert_eq!(b.tick(0.25), 0.0625);
    a.clear();
    a.clear();
    assert_eq!(a.tick(0.25), 0.0625);
    assert_eq!(b.tick(0.0), 0.046875);
    let mut gain = Gain(-0.25);
    gain.clear();
    assert_eq!(gain.tick(0.5), -0.125);
}
