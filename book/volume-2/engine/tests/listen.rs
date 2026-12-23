#![forbid(unsafe_code)]
use relay::host::*;
use relay::plan::{Op, Plan, SCORE, witness};
use relay::*;
use std::cell::Cell;
use std::hint::black_box;
use std::time::Instant;

// ANCHOR: i01
#[test]
fn lab01_reset() {
    let mut gain = Gain(0.5);
    let mut line = Delay::<2>::default();
    assert_eq!(gain.tick(0.5), 0.25);
    gain.reset();
    assert_eq!(gain.tick(-0.5), -0.25);
    assert_eq!(line.tick(0.5), 0.0);
    line.reset();
    let mut y = [0.0, 0.0, 0.5, 0.0, -0.25, 0.0, 0.0];
    process(&mut line, &mut y);
    assert_eq!(y, [0.0, 0.0, 0.0, 0.0, 0.5, 0.0, -0.25]);
    assert_eq!(Delay::<0>::default().tick(-0.125), -0.125);
}
// ANCHOR_END: i01

pub struct Bias(pub f32);
impl Stage for Bias {
    fn tick(&mut self, x: f32) -> f32 {
        x + self.0
    }
    fn reset(&mut self) {}
}

// ANCHOR: i02
#[test]
fn lab02_chain() {
    let mut a = (Strip(Gain(0.5)) | Strip(Bias(0.125)) | Strip(Delay::<1>::default())).0;
    let mut b = (Strip(Gain(0.5)) | (Strip(Bias(0.125)) | Strip(Delay::<1>::default()))).0;
    let mut c = (Strip(Bias(0.125)) | Strip(Gain(0.5)) | Strip(Delay::<1>::default())).0;
    let x = [0.5, 0.0];
    assert_eq!(x.map(|s| a.tick(s)), [0.0, 0.375]);
    assert_eq!(x.map(|s| b.tick(s)), [0.0, 0.375]);
    assert_eq!(x.map(|s| c.tick(s)), [0.0, 0.3125]);
    a.reset();
    assert_eq!(a.tick(0.0), 0.0);
}
// ANCHOR_END: i02

// ANCHOR: i03
#[test]
fn lab03_alignment() {
    let mut graph = Pair(
        Chain(Gain(0.5), Delay::<2>::default()),
        Delay::<2>::default(),
    );
    let mut tags = [[0.0; 2]; 8];
    tags[0][0] = 0.5;
    tags[1][1] = -0.25;
    tags[4][0] = 0.125;
    tags[5][1] = 0.75;
    let got = tags.map(|pair| graph.frame(pair));
    let mut expected = [[0.0; 2]; 8];
    expected[2][0] = 0.25;
    expected[3][1] = -0.25;
    expected[6][0] = 0.0625;
    expected[7][1] = 0.75;
    assert_eq!(got, expected);
    assert_ne!(got.map(|[l, r]| [r, l]), expected);
}
// ANCHOR_END: i03

// ANCHOR: i04
#[test]
fn lab04_hop() {
    let input = [0.5, -0.25, 0.125, -0.75, 0.0, 0.0, 0.25, 0.0, 0.0, 0.0];
    for cut in 0..=input.len() {
        let mut copy = input;
        let mut fixed = Steady::default();
        process(&mut fixed, &mut copy[..cut]);
        process(&mut fixed, &mut copy[cut..]);
        assert_eq!(&copy[..3], &[0.0; 3]);
        assert_eq!(&copy[3..], &input[..7]);
    }
    let sizes = |data: &[f32]| data.chunks(4).map(|c| c.len()).collect::<Vec<_>>();
    assert_eq!(sizes(&input[..7]), [4, 3]);
    assert_eq!(
        [sizes(&input[..2]), sizes(&input[2..7])].concat(),
        [2, 4, 1]
    );
}
// ANCHOR_END: i04

// ANCHOR: i05
#[test]
fn lab05_route() {
    let src = [0.5, 0.0, 0.0, -0.25, 0.125, 0.75];
    let mut dst = [9.0; 6];
    assert!(!planar(&src[..5], &mut dst[..5]));
    assert!(!planar(&src, &mut dst[..4]));
    assert_eq!(dst, [9.0; 6]);
    assert!(planar(&src, &mut dst));
    assert_eq!(dst, [0.5, 0.0, 0.125, 0.0, -0.25, 0.75]);
    let mut back = [0.0; 6];
    assert!(weave(&dst, &mut back));
    assert_eq!(back, src);
    assert!(weave(&[], &mut []));
}
// ANCHOR_END: i05

// ANCHOR: i06
fn component(y: &[f32], k: f64) -> f64 {
    let mut i = 0.0;
    let mut q = 0.0;
    for (n, &x) in y.iter().enumerate() {
        let phase = std::f64::consts::TAU * k * n as f64 / 16.0;
        i += f64::from(x) * phase.cos();
        q += f64::from(x) * phase.sin();
    }
    2.0 * i.hypot(q) / y.len() as f64
}
#[test]
fn lab06_foldback() {
    let mut probe = DoubleRate::default();
    let impulse = [0.5, 0.0, 0.0, 0.0];
    let expected = [1.0, 18.0, 1.0, 0.0].map(|n| n / 256.0);
    assert_eq!(impulse.map(|x| probe.tick(x)), expected);
    probe.tick(-0.25); // Both the previous input and its midpoint cube are nonzero.
    probe.reset();
    assert_eq!(impulse.map(|x| probe.tick(x)), expected);
    assert_eq!(impulse.map(|x| probe.tick(-x)), expected.map(|y| -y));

    // Start the periodic measurement with fresh state.
    let x: [f32; 80] = std::array::from_fn(|n| {
        (0.5 * (std::f64::consts::TAU * 3.0 * n as f64 / 16.0).sin()) as f32
    });
    let plain = x.map(|x| x * x * x);
    let mut over = DoubleRate::default();
    let filtered = x.map(|sample| over.tick(sample));
    for (signal, want7, want3) in [
        (plain, 0.03125, 0.09375),
        (filtered, 0.013872755, 0.069279064),
    ] {
        let folded = component(&signal[16..], 7.0);
        let wanted = component(&signal[16..], 3.0);
        println!("fold {folded:.7} fundamental {wanted:.7} FS");
        assert!((folded - want7).abs() < 0.0000001);
        assert!((wanted - want3).abs() < 0.0000001);
    }
}
// ANCHOR_END: i06

// ANCHOR: i07
#[test]
fn lab07_port() {
    assert_eq!(join(&mut Duplicate, &mut Left, -0.5), -0.5);
    assert_eq!(join(&mut Left, &mut Duplicate, [0.5, -0.25]), [0.5, 0.5]);
}
// ANCHOR_END: i07

// ANCHOR: i08
#[test]
fn lab08_workspace() {
    let mut stage = Delay::<2>::default();
    let mut work = Work::default();
    let a = work.render(&mut stage, &[0.5, -0.25]).unwrap();
    assert_eq!(a, [0.0, 0.0]);
    let start = a.as_ptr();
    assert!(work.render(&mut stage, &[0.0; 17]).is_none());
    let b = work.render(&mut stage, &[0.0; 16]).unwrap();
    assert_eq!(start, b.as_ptr());
    assert_eq!(&b[..3], &[0.5, -0.25, 0.0]);
    println!(
        "Work size {} align {}",
        size_of::<Work>(),
        align_of::<Work>()
    );
}
// ANCHOR_END: i08

// ANCHOR: i09
#[test]
fn lab09_threads() {
    fn transferable<T: Send>() {}
    fn shareable<T: Sync>() {}
    transferable::<Delay<2>>();
    shareable::<Delay<2>>();
    let mut line = Delay::<2>::default();
    line.tick(0.5);
    let worker = std::thread::spawn(move || {
        assert_eq!(line.tick(-0.25), 0.0);
        line
    });
    let mut returned = worker.join().unwrap();
    assert_eq!(returned.tick(0.0), 0.5);
    assert_eq!(returned.tick(0.0), -0.25);
}
// ANCHOR_END: i09

// ANCHOR: i10
#[test]
fn lab10_events() {
    let mut ring = Ring::default();
    let (mut tx, mut rx) = ring.split();
    let mut gain = 0.0;
    for pair in [(1, 2), (1, 5), (1, 7), (3, 8)] {
        tx.push(pair.0, pair.1).unwrap();
    }
    assert_eq!(tx.push(4, 2), Err(Reject::Full));
    assert_eq!(rx.before(0, &mut gain).applied, 0);
    let m = rx.before(1, &mut gain);
    assert_eq!((m.inspected, m.applied, gain), (2, 2, 0.625));
    assert_eq!(tx.push(2, 8), Err(Reject::BadEvent));
    tx.push(4, 0).unwrap();
    assert_eq!(rx.before(2, &mut gain).late, 1);
    assert_eq!(gain, 0.625);
    assert_eq!(rx.before(3, &mut gain).applied, 1);
    assert_eq!(gain, 1.0);
    rx.before(4, &mut gain);
    assert_eq!(gain, 0.0);
}
// ANCHOR_END: i10

// ANCHOR: i11
#[test]
fn lab11_stream() {
    let mut d = Delivery {
        rate: 48000,
        channels: 1,
        frames: 64,
    };
    assert!(d.matches());
    d.channels = 2;
    assert!(!d.matches());
    let mut stream = Stream::default();
    let mut y = [0.0; 64];
    assert!(stream.fill(64, &mut y));
    assert_eq!(y, [0.125; 64]);
    assert!(!stream.fill(63, &mut y));
    assert_eq!(y, [0.0; 64]);
    assert!(!stream.fill(64, &mut y));
    assert_eq!(y, [0.0; 64]);
}
// ANCHOR_END: i11

// ANCHOR: i12
#[test]
fn lab12_width() {
    for n in 0..=67 {
        let mut y = [0.5; 68];
        trim(&mut y[..n], -0.5);
        assert_eq!(y[n], 0.5);
        assert!(y[..n].iter().all(|s| *s == -0.25));
    }
    for n in [64, 4096] {
        let mut y = vec![0.25; n];
        trim(&mut y, -1.0);
        let mut ns = [0u128; 33];
        for value in &mut ns {
            let start = Instant::now();
            for _ in 0..256 {
                trim(black_box(&mut y), black_box(-1.0));
            }
            *value = start.elapsed().as_nanos();
            assert_eq!(y[0], -0.25);
        }
        ns.sort();
        println!(
            "{n} frames x 256 calls. Median {} max {} ns per batch",
            ns[16], ns[32]
        );
    }
}
// ANCHOR_END: i12

// ANCHOR: i13
#[test]
fn lab13_fixed() {
    let mut s = Chain(Gain(0.5), Delay::<2>::default());
    assert_eq!([0.5, 0.0, 0.0].map(|x| s.tick(x)), [0.0, 0.0, 0.25]);
}
// ANCHOR_END: i13

// ANCHOR: i14
#[test]
fn lab14_oracle() {
    assert_eq!(Gain(0.5).tick(-0.25), -0.125);
}
// ANCHOR_END: i14

// ANCHOR: i15
#[test]
fn lab15_prediction() {
    for impulse in [0.5, -0.25] {
        let mut model = Chain(Gain(0.5), Delay::<2>::default());
        let mut y = [impulse, 0.0, 0.0];
        process(&mut model, &mut y);
        assert_eq!(y, [0.0, 0.0, impulse * 0.5]);
        model.tick(impulse);
        model.reset();
        let mut zeros = [0.0; 3];
        process(&mut model, &mut zeros);
        assert_eq!(zeros, [0.0; 3]);
    }
}
// ANCHOR_END: i15

// ANCHOR: i16
#[test]
fn lab16_fault() {
    let count = Cell::new(0);
    {
        let mut handle = Guard::new(&count);
        let mut out = [0.5; 2];
        assert!(!handle.call(&[0.25], &mut out, false));
        assert_eq!(out, [0.0; 2]);
        assert!(!handle.call(&[f32::NAN, 0.0], &mut out, false));
        assert!(handle.call(&[0.0, 0.25], &mut out, false));
        assert_eq!(out, [0.0, 0.25]);
        assert!(!handle.call(&[0.5; 2], &mut out, true));
        assert_eq!(out, [0.0; 2]);
        assert!(!handle.call(&[0.5; 2], &mut out, false));
        assert_eq!(out, [0.0; 2]);
        assert_eq!(count.get(), 0);
    }
    assert_eq!(count.get(), 1);
}
// ANCHOR_END: i16

// ANCHOR: i17
#[test]
fn lab17_peer() {
    let mut a = Plan::prepare(&SCORE).unwrap();
    let mut b = Plan::prepare(&SCORE).unwrap();
    a.tick(0.5);
    b.tick(-0.25);
    b.tick(0.5);
    b.reset();
    assert_eq!([b.tick(0.0), b.tick(0.0)], [0.0, 0.0]);
    for n in 1..=8 {
        let mut peer = Plan::prepare(&[Op::Delay(n)]).unwrap();
        for _ in 0..=n {
            peer.tick(0.25);
        }
        peer.reset();
        for _ in 0..n {
            assert_eq!(peer.tick(0.0), 0.0);
        }
    }
    assert_eq!(a.tick(0.0), 0.0);
    assert_eq!(a.tick(0.0), 0.25);
    let mut wrong = Plan::prepare(&SCORE).unwrap();
    wrong.tick(0.5);
    wrong.tick(-0.25);
    assert_ne!(wrong.tick(0.0), 0.0);
}
// ANCHOR_END: i17

// ANCHOR: i18
#[test]
fn lab18_dispatch() {
    for q in -8..=8 {
        for n in 1..=8 {
            let mut plan = Plan::prepare(&[Op::Delay(n), Op::Gain(q)]).unwrap();
            assert_eq!(plan.tick(-0.5), 0.0);
            for _ in 1..n {
                assert_eq!(plan.tick(0.0), 0.0);
            }
            assert_eq!(plan.tick(0.0), -f32::from(q) / 16.0);
        }
    }
    for bad in [&[Op::Delay(0)][..], &[Op::Gain(-9)], &[Op::Gain(0); 5], &[]] {
        assert!(Plan::prepare(bad).is_none());
    }
}
// ANCHOR_END: i18

// ANCHOR: i19
#[test]
fn lab19_rounding() {
    let eps = black_box(1.0_f32 / 8192.0);
    let a = 1.0 + eps;
    let b = 1.0 - eps;
    assert_eq!((a * b - 1.0).to_bits(), 0);
    assert_eq!(a.mul_add(b, -1.0), -eps * eps);
    assert_eq!((black_box(f32::MIN_POSITIVE) * 0.5).to_bits(), 0x00400000);
    assert_eq!(Gain(0.5).tick(-0.0).to_bits(), 0x80000000);
}
// ANCHOR_END: i19

// ANCHOR: i20
#[test]
fn lab20_engine() {
    assert_eq!(witness(), [0.0, 0.0, 0.25, -0.125]);
    for x in [
        [0.5, 0.0, 0.0, 0.0],
        [0.25; 4],
        [0.0; 4],
        [0.5, -0.25, 0.125, -0.375],
    ] {
        let oracle = [0.0, 0.0, x[0] * 0.5, x[1] * 0.5, x[2] * 0.5, x[3] * 0.5];
        for cut in 0..=4 {
            let mut a = Chain(Gain(0.5), Delay::<2>::default());
            let mut b = Plan::prepare(&SCORE).unwrap();
            for stage in [&mut a as &mut dyn Stage, &mut b] {
                for _ in 0..2 {
                    let mut input = [x[0], x[1], x[2], x[3], 0.0, 0.0];
                    let (first, second) = input.split_at_mut(cut);
                    process(stage, first);
                    process(stage, second);
                    assert_eq!(input, oracle);
                    stage.tick(-0.5);
                    stage.reset();
                }
            }
        }
    }
}
// ANCHOR_END: i20
