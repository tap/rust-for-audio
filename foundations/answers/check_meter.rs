#[test]
fn contrast() {
    assert_eq!(meter(&[]), (0.0, 0.0));
    let (peak, rms) = meter(&[-0.5, 0.25]);
    assert_eq!(peak, 0.5);
    assert!((rms - (5.0_f32 / 32.0).sqrt()).abs() <= 0.000001);
    let mut audio = [-0.5, 0.0, -0.25];
    center(&mut audio);
    assert_eq!(audio, [-0.25, 0.25, 0.0]);
    center(&mut []);
}
