#[test]
fn preserve_order() {
    struct Offset;
    impl Stage for Offset {
        fn tick(&mut self, x: f32) -> f32 {
            x + 0.25
        }
    }
    let mut audio = [-0.25, 0.5];
    chain(&mut Offset, &mut Gain(0.5), &mut audio);
    assert_eq!(audio, [0.0, 0.375]);
    let mut pole = Pole { y: 0.5 };
    chain(&mut pole, &mut Offset, &mut []);
    assert_eq!(pole.y, 0.5);
    chain(&mut pole, &mut Offset, &mut audio);
    assert_eq!(audio, [0.625, 0.625]);
    assert_eq!(pole.y, 0.375);
}
