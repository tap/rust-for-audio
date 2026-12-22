#[test]
fn fresh_and_existing() {
    let path = "out/copy.wav";
    let source = [-32768, 0, 32767];
    assert_eq!(
        recover("missing/copy.wav", &source).unwrap_err().kind(),
        io::ErrorKind::NotFound
    );
    assert_eq!(
        recover(path, &[]).unwrap_err().kind(),
        io::ErrorKind::InvalidInput
    );
    assert_eq!(
        recover(path, &vec![0; 48_001]).unwrap_err().kind(),
        io::ErrorKind::InvalidInput
    );
    assert!(recover(path, &source).unwrap());
    assert!(!recover(path, &[1, 2, 3]).unwrap());
    assert_eq!(pcm::read(path).unwrap(), source);
}
