#[test]
fn all_cuts() {
    for cut in 0..=4 {
        let osc = Osc {
            phase: 0.75,
            pitch: Hertz(6_000.0),
            rate: SampleRate(48_000.0),
        };
        let take = render(osc, cut);
        assert_eq!(take.end, 0.25);
        assert_eq!(take.samples, [0.375, 0.4375, 0.0, 0.0625]);
    }
}
