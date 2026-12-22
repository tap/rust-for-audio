// ANCHOR: response
use tone_dsp::{Delay, Pole};

fn close(actual: f32, target: f32) -> bool {
    actual.is_finite()
        && target.is_finite()
        && (actual - target).abs() <= 1e-7 + 1e-6 * target.abs()
}

#[test]
fn tolerance_contract() {
    assert!(!close(0.0001, 0.0));
    assert!(close(1e-7, 0.0));
    assert!(!close(1.0000001e-7, 0.0));
    assert!(!close(-1.5e-7, 0.0));
    assert!(close(0.00000005, 0.0));
    assert!(close(0.5000005, 0.5));
    assert!(!close(0.500002, 0.5));
    assert!(!close(-0.500002, -0.5));
    assert!(close(-0.5000005, -0.5));
    assert!(!close(f32::NAN, 0.0));
    assert!(!close(0.0, f32::INFINITY));
}

#[test]
fn impulse() {
    let mut line = Delay::<3>::new();
    let mut pole = Pole::default();
    for (index, expected) in [0.1, 0.075, 0.05625, 0.0421875, 0.031640625]
        .into_iter()
        .enumerate()
    {
        let x = if index == 0 { 0.4 } else { 0.0 };
        let delayed = if index == 3 { 0.4 } else { 0.0 };
        assert_eq!(line.tick(x), delayed);
        assert!(close(pole.tick(x), expected), "frame {index}");
    }
}
// ANCHOR_END: response
