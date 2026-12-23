#![deny(unsafe_op_in_unsafe_fn)]
// ANCHOR: ffi
// SAFETY: private ABI built together with half.hpp for x86_64 Linux GNU.
unsafe extern "C" {
    fn half_block(src: *const f32, dst: *mut f32, n: usize) -> i32;
}
fn attenuate(input: &[f32], output: &mut [f32]) -> bool {
    output.fill(0.0);
    if !(1..=64).contains(&input.len())
        || input.len() != output.len()
        || input.iter().any(|x| !x.is_finite() || x.abs() > 1.0)
    {
        return false;
    }
    // SAFETY: initialized, 4-aligned nonempty f32 slices, disjoint via the
    // exclusive borrow. Equal lengths <= 64 bound each span to 256 bytes.
    // C++ reads input, fills output, retains nothing and cannot unwind.
    let status = unsafe { half_block(input.as_ptr(), output.as_mut_ptr(), input.len()) };
    if status != 0 {
        output.fill(0.0);
    }
    status == 0
}
// ANCHOR_END: ffi

fn main() {
    let mut y = [1.0; 2];
    assert!(!attenuate(&[1.0], &mut y));
    assert_eq!(y, [0.0; 2]);
    assert!(!attenuate(&[1.0, f32::NAN], &mut y));
    assert!(attenuate(&[-0.25, 0.5], &mut y));
    assert_eq!(y, [-0.125, 0.25], "check native gain");
    let mut full = [0.0; 64];
    assert!(attenuate(&[0.5; 64], &mut full));
    assert_eq!(full, [0.25; 64]);
    assert!(!attenuate(&[0.0; 65], &mut [0.0; 65]));
}
