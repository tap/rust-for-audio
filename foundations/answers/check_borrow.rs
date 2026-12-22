#[test]
fn original_storage() {
    let mut samples = Vec::with_capacity(7);
    samples.extend([0.25, -0.5, 0.125]);
    let address = samples.as_ptr();
    let capacity = samples.capacity();
    assert_eq!(apply(&mut samples, -0.5), capacity);
    assert_eq!(samples.as_ptr(), address);
    assert_eq!(samples.capacity(), capacity);
    assert_eq!(samples, [-0.125, 0.25, -0.0625]);
    assert_eq!(apply(&mut Vec::new(), 0.5), 0);
}
