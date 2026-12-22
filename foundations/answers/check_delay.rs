#[test]
fn wrap_and_isolate() {
    fn exercise<const N: usize>() {
        let mut a = Delay::<N>::new();
        let mut b = Delay::<N>::new();
        let input = [-0.5, 0.25, 0.0, 0.375, 0.0, -0.125, 0.0, 0.0, 0.0];
        for (i, x) in input.into_iter().enumerate() {
            let expected = if i < N { 0.0 } else { input[i - N] };
            assert_eq!(a.tick(x), expected);
            assert_eq!(b.tick(0.0), 0.0);
        }
    }
    exercise::<0>();
    exercise::<1>();
    exercise::<2>();
    exercise::<3>();
}
