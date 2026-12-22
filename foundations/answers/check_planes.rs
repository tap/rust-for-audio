#[test]
fn layouts() {
    let mut out = [0.125; 6];
    let input = [-0.25, 0.5, 0., -0.125, 0.25, 0.];
    assert!(!route(&input[..5], &mut out[..5]));
    assert!(!route(&input, &mut out[..4]));
    assert!(!route(&input[..4], &mut out));
    assert_eq!(out, [0.125; 6]);
    assert!(route(&[], &mut []));
    assert!(route(&input, &mut out));
    assert_eq!(out, [-0.25, 0., 0.25, 0.5, -0.125, 0.]);
}
