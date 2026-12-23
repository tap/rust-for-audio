#![forbid(unsafe_code)]
include!(env!("REPAIRS"));

// ANCHOR: tasks
#[test]
fn task01() {
    let mut x = [0.5, -0.25, 0.0, 0.125];
    monitor(&mut x);
    assert_eq!(x, [0.25, -0.125, 0.0, 0.0625]);
    let mut one = [-0.375];
    monitor(&mut one);
    assert_eq!(one, [-0.1875]);
    monitor(&mut []);
}
#[test]
fn task02() {
    assert_eq!([0.5, 0.0, -0.5].map(order), [0.375, 0.125, -0.125]);
}
#[test]
fn task05() {
    let mut p = [0.5, -0.125, -0.25, 0.75];
    assert!(!mute(&mut p[..3]));
    assert_eq!(p, [0.5, -0.125, -0.25, 0.75]);
    assert!(mute(&mut p));
    assert_eq!(p, [0.5, -0.125, 0.0, 0.0]);
    let mut one = [-0.375, 0.125];
    assert!(mute(&mut one));
    assert_eq!(one, [-0.375, 0.0]);
    assert!(mute(&mut []));
}
#[test]
fn task10() {
    let mut ring = relay::host::Ring::default();
    let (mut tx, mut rx) = ring.split();
    tx.push(0, 2).unwrap();
    tx.push(2, 4).unwrap();
    assert_eq!(mix(&mut rx), [0.125, 0.125, 0.25]);
    let (mut tx, mut rx) = ring.split();
    tx.push(1, 0).unwrap();
    assert_eq!(mix(&mut rx), [0.5, 0.0, 0.0]);
}
#[test]
fn task11() {
    let ok = |rate, channels, frames| {
        accept(Delivery {
            rate,
            channels,
            frames,
        })
    };
    assert!(ok(48000, 1, 64));
    assert!(!ok(44100, 1, 64));
    assert!(!ok(48000, 2, 64));
    assert!(!ok(48000, 1, 128));
}
#[test]
fn task20() {
    assert_eq!(
        tail([0.5, 0.0, -0.25, 0.125]),
        [0.0, 0.0, 0.25, 0.0, -0.125, 0.0625]
    );
    assert_eq!(
        tail([0.0, -0.25, 0.0, 0.5]),
        [0.0, 0.0, 0.0, -0.125, 0.0, 0.25]
    );
}
// ANCHOR_END: tasks
