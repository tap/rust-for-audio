use learner::{Pole, Stage};
fn main() {
    let mut a = Pole { state: 0.0 };
    let mut b = Pole { state: 0.0 };
    for (x, y) in [
        (0.5, 0.125),
        (0., 0.09375),
        (0., 0.0703125),
        (-0.5, -0.072265625),
    ] {
        assert_eq!(Stage::tick(&mut a, x), y);
        assert_eq!(a.state, y);
        assert_eq!(Stage::tick(&mut b, 0.), 0.);
    }
}
