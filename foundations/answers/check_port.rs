#[test]
fn signed_input() {
    assert_eq!(
        route([-0.5, -0.375, 0.125, 0.375, 0.5], &mut Over(0.375)),
        [true, false, false, false, true]
    );
    assert!(route([], &mut Over(0.0)).is_empty());
    assert_eq!(route([0.0, -0.25], &mut Over(0.0)), [false, true]);
    assert_eq!(route([-0.25, 0.5], &mut Level), [0.25, 0.5]);
}
