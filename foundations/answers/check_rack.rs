#[test]
fn preserve_order_and_history() {
    struct Accumulate(f32);
    impl Stage for Accumulate {
        fn tick(&mut self, x: f32) -> f32 {
            self.0 += x;
            self.0
        }
    }
    assert_eq!(route(&mut [], -0.5), -0.5);
    let mut stages: Vec<Box<dyn Stage>> = vec![
        Box::new(Gain(-0.5)),
        Box::new(Accumulate(0.125)),
        Box::new(Clip(0.25)),
    ];
    assert_eq!(route(&mut stages, 0.5), -0.125);
    assert_eq!(route(&mut stages, 0.5), -0.25);
    assert_eq!(route(&mut stages, -0.25), -0.25);
    assert_eq!(route(&mut stages, -0.25), -0.125);
}
