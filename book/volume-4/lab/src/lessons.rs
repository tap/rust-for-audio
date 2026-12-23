//! Runnable observations for IV.01–34. A failing assertion fails the lesson.
use super::{language::*, machine::*};
const START: &str = "(gain(4)|delay(2))";
const X: [f32; 4] = [0.5, -0.25, 0.0, 0.0];
const Y: [f32; 4] = [0.0, 0.0, 0.25, -0.125];

fn checked(text: &str) -> Checked {
    Checked::read(text).unwrap()
}
fn plan(text: &str) -> Plan {
    Plan::lower(&checked(text))
}
fn build(text: &str) -> Machine {
    Machine::start(plan(text))
}
fn bits(data: &[f32]) -> Vec<u32> {
    data.iter().map(|v| v.to_bits()).collect()
}

// ANCHOR: frontend
#[test]
fn iv_01_trace() {
    let y = reference(&checked(START), &X);
    assert_eq!(y, Y);
    assert_eq!(build(START).render(&X), Y);
    assert_ne!(build("(gain(2)|delay(2))").render(&X), Y);
    println!("reference and compiled plan {y:?}");
}
#[test]
fn iv_02_group() {
    for s in [
        "gain(4)|delay(2)",
        "gain(4) ",
        "pole(1)",
        "parallel<gain(2),gain(4)>",
    ] {
        assert!(parse(s).is_err());
    }
    assert_eq!(parse(START).unwrap().text(), START);
}
#[test]
fn iv_03_span() {
    for (s, at, reason) in [
        ("gain(-0)", 6, "negative zero"),
        ("gain(04)", 6, ")"),
        ("gain(+4)", 5, "digit"),
        ("(gain(4)delay(2))", 8, "|"),
        ("gain(4)!", 7, "trailing input"),
        ("gain(π)", 5, "graphic ASCII"),
    ] {
        assert_eq!(parse(s).unwrap_err(), Fault(at, reason));
    }
    println!("{:?}", parse(START).unwrap());
}
#[test]
fn iv_04_tree() {
    let a = "((gain(4)|delay(2))|gain(1))";
    let b = "(gain(4)|(delay(2)|gain(1)))";
    assert_ne!(parse(a).unwrap(), parse(b).unwrap());
    for s in [a, b] {
        assert_eq!(checked(s).tree().text(), s);
    }
    assert_eq!(plan(a), plan(b));
}
#[test]
fn iv_05_stream() {
    let mut m = build(START);
    assert_eq!(m.render(&X[..2]), [0., 0.]);
    assert!(m.render(&[]).is_empty());
    assert_eq!(m.render(&X[2..]), Y[2..]);
    assert_eq!(
        m.render(&[f32::NAN, 1.5, 0.5, 0.0, 0.0]),
        [0., 0., 0., 0., 0.25]
    );
    assert_eq!(m.replaced, 2);
    assert_eq!(build("delay(2)").render(&[0., 0.]), [0., 0.]);
}
#[test]
fn iv_06_budget() {
    assert_eq!(
        Checked::read("(gain(8)|delay(0))").unwrap_err(),
        Fault(9, "parameter range")
    );
    for edge in ["gain(-8)", "gain(8)", "delay(8)"] {
        checked(edge);
    }
    for bad in ["delay(9)", "gain(9)", "gain(-9)"] {
        assert!(Checked::read(bad).is_err());
    }
    let mut s = "gain(4)".to_string();
    for _ in 1..8 {
        s = format!("({s}|gain(1))");
    }
    checked(&s);
    assert_eq!(parse(&format!("({s}|gain(1))")).unwrap_err().1, "depth");
    let mut t = "delay(8)".to_string();
    for _ in 0..4 {
        t = format!("({t}|{t})");
    }
    assert_eq!(plan(&t).latency(), 128);
    assert_eq!(
        parse(&format!("({t}|gain(1))")).unwrap_err().1,
        "node count"
    );
    assert_eq!(parse(&"a".repeat(1025)).unwrap_err().1, "bytes");
}
// ANCHOR_END: frontend

// ANCHOR: lowering
#[test]
fn iv_07_slots() {
    let p = plan("(delay(2)|(gain(4)|delay(3)))");
    assert_eq!(
        p.ops(),
        [
            Op::Ring { base: 0, len: 2 },
            Op::Scale(0.5),
            Op::Ring { base: 2, len: 3 }
        ]
    );
    assert_eq!(p.latency(), 5);
    println!("{p:?}");
}
#[test]
fn iv_08_order() {
    let left = checked("(gain(-4)|delay(1))");
    let right = checked("(delay(1)|gain(-4))");
    let a = Machine::start(Plan::lower(&left)).render(&X);
    let b = Machine::start(Plan::lower(&right)).render(&X);
    assert_eq!(a, b);
    assert_eq!(a[0].to_bits(), 0x0000_0000);
    assert_eq!(b[0].to_bits(), 0x8000_0000);
    assert_eq!(bits(&a), bits(&reference(&left, &X)));
    assert_eq!(bits(&b), bits(&reference(&right, &X)));
    println!("zero bits {:08x} {:08x}", a[0].to_bits(), b[0].to_bits());
}
#[test]
fn iv_09_drain() {
    for a in 1..=8 {
        for b in 1..=8 {
            let mut m = build(&format!("(delay({a})|delay({b}))"));
            assert_eq!(m.tick(0.5), 0.0);
            let tail = m.render(&vec![0.; a + b]);
            assert_eq!(tail[a + b - 1], 0.5);
            assert!(tail[..a + b - 1].iter().all(|x| *x == 0.));
            assert_eq!(m.tick(0.), 0.);
        }
    }
}
#[test]
fn iv_10_elide() {
    let mut p = plan("(gain(8)|(delay(1)|gain(0)))");
    p.simplify();
    assert_eq!(p.ops(), [Op::Ring { base: 0, len: 1 }, Op::Scale(0.)]);
    let mut m = Machine::start(p);
    assert_eq!(m.tick(-0.5), 0.);
    assert_eq!(m.tick(0.).to_bits(), (-0.0f32).to_bits());
}
// ANCHOR_END: lowering

// ANCHOR: linked
#[test]
fn iv_11_layout() {
    assert_eq!(std::mem::size_of::<usize>(), 8);
    assert_eq!(std::mem::size_of::<f32>(), 4);
    assert_eq!(1_u32.to_ne_bytes(), [1, 0, 0, 0]);
}
#[test]
fn iv_12_ssa() {
    let z = 2f32.powi(-13);
    let product = (1. + z) * (1. - z);
    assert_eq!(product, 1.);
    assert_eq!((product - 1.).to_bits(), 0);
    assert_eq!((1. + z).mul_add(1. - z, -1.), -2f32.powi(-26));
}
#[test]
fn iv_13_signature() {
    let scale: extern "C" fn(f32, f32) -> f32 = fixed::scale;
    let witness: extern "C" fn(f32, f32) -> f32 = fixed::witness;
    assert_eq!(scale(0.5, 0.25), 0.125);
    let z = 2f32.powi(-13);
    assert_eq!(witness(1. + z, 1. - z).to_bits(), 0);
}
#[test]
fn iv_14_scalar() {
    let mut m = build("gain(4)");
    for x in [-0., 0., 1., -0.75, f32::MIN_POSITIVE] {
        let y = fixed::scale(x, 0.5);
        assert_eq!(m.tick(x).to_bits(), y.to_bits());
        println!("{x:e} -> {:08x}", y.to_bits());
    }
    assert_eq!(fixed::scale(f32::MIN_POSITIVE, 0.5).to_bits(), 0x00400000);
}
#[test]
fn iv_15_block() {
    let mut out = [-1.; 4];
    assert!(!fixed::block(&X[..3], &mut out, 0.5));
    assert_eq!(out, [-1.; 4]);
    assert!(fixed::block(&X, &mut out, 0.5));
    assert_eq!(out, [0.25, -0.125, 0., 0.]);
    assert!(!fixed::block(&[0.; 129], &mut [0.; 129], 0.5));
    assert!(fixed::block(&[], &mut [], 0.5));
}
#[test]
fn iv_16_state() {
    let mut a = fixed::Two::default();
    let mut b = fixed::Two::default();
    let mut m = build(START);
    for (x, y) in X.into_iter().zip(Y) {
        assert_eq!(a.tick(x), y);
        assert_eq!(m.tick(x), y);
        assert_eq!(b.tick(0.), 0.);
    }
    a.tick(1.);
    a.reset();
    assert_eq!(a.tick(0.), 0.);
    assert_eq!(a.tick(0.), 0.);
}
// ANCHOR_END: linked
