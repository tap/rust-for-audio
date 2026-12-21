use learner::gain;
fn main() {
    let mut data = vec![0.5_f32, -0.25, 0.0];
    let original_storage = data.as_ptr();
    gain(&mut data, 0.5);
    assert_eq!(data, [0.25, -0.125, 0.]);
    assert_eq!(original_storage, data.as_ptr());
    gain(&mut data, -0.5);
    assert_eq!(data, [-0.125, 0.0625, 0.]);
    gain(&mut Vec::new(), 0.5);
}
