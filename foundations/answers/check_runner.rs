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

    // The two stages observe one log. An interleaved runner would write 1,2,1,2.
    use std::cell::RefCell;
    struct Record<'a>(u8, &'a RefCell<Vec<u8>>);
    impl Stage for Record<'_> {
        fn tick(&mut self, x: f32) -> f32 {
            self.1.borrow_mut().push(self.0);
            x
        }
    }
    let log = RefCell::new(Vec::new());
    chain(&mut Record(1, &log), &mut Record(2, &log), &mut audio);
    assert_eq!(log.into_inner(), [1, 1, 2, 2]);
}
