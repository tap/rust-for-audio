#[test]
fn offset_and_empty() {
    let mut frames = 3;
    let mut audio = [0.25, -0.5, 0.0, 0.5];
    process(&mut [], &mut frames);
    assert_eq!(frames, 3);
    process(&mut audio, &mut frames);
    assert_eq!(audio, [0.125, -0.125, 0.0, 0.125]);
    assert_eq!(frames, 7);
}
