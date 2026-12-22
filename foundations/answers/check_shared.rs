#[test]
fn preserve_committed_history() {
    let a = Rc::new(Control {
        gain: Cell::new(0.125),
        history: RefCell::new(vec![0.125]),
    });
    let b = Rc::clone(&a);
    {
        let held = a.history.borrow_mut();
        assert!(!b.set(0.5));
        assert_eq!(a.gain.get(), 0.125);
        assert_eq!(&*held, &[0.125]);
    }
    assert!(b.set(0.25));
    assert!(a.set(0.25));
    assert!(a.set(0.0));
    assert_eq!(b.gain.get(), 0.0);
    assert_eq!(&*b.history.borrow(), &[0.125, 0.25, 0.25, 0.0]);
}
