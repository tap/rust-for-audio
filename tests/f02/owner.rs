//! Local, offline F02 harness only. No callback or thread transfer.
mod local {
    use std::ffi::c_void;
    use std::ptr::NonNull;

    unsafe extern "C" {
        fn f02_create(fault: i32) -> *mut c_void;
        fn f02_reset(handle: *mut c_void, fault: i32) -> i32;
        fn f02_process(
            handle: *mut c_void,
            input: *const f32,
            output: *mut f32,
            frames: usize,
            fault: i32,
        ) -> i32;
        fn f02_destroy(handle: *mut c_void, fault: i32) -> i32;
        fn f02_count(which: i32) -> usize;
    }

    // The sole owning token. NonNull supplies neither Send nor Sync.
    pub(super) struct Owner {
        ptr: NonNull<c_void>,
        failed: bool,
        pub(super) cleanup_fault: bool,
    }

    impl Owner {
        pub(super) fn new(fault: i32) -> Option<Self> {
            // SAFETY: test selector only. Null means no ownership transferred.
            NonNull::new(unsafe { f02_create(fault) }).map(|ptr| Self {
                ptr,
                failed: false,
                cleanup_fault: false,
            })
        }

        pub(super) fn reset(&mut self, fault: bool) -> bool {
            if self.failed {
                return false;
            }
            // SAFETY: the live handle is unique and confined to its creating thread.
            self.failed = unsafe { f02_reset(self.ptr.as_ptr(), i32::from(fault)) } != 0;
            !self.failed
        }

        pub(super) fn process(
            &mut self,
            input: &[f32],
            output: &mut [f32],
            late_error: bool,
        ) -> bool {
            output.fill(0.);
            if self.failed
                || !(1..=64).contains(&input.len())
                || input.len() != output.len()
                || input.iter().any(|x| !x.is_finite() || x.abs() > 1.)
            {
                return false;
            }
            // SAFETY: initialized, aligned, disjoint slices live for this call.
            // 1..=64 mono frames, at most 256 bytes each. C++ retains neither.
            // &mut self is the only access to the live state and workspace.
            self.failed = unsafe {
                f02_process(
                    self.ptr.as_ptr(),
                    input.as_ptr(),
                    output.as_mut_ptr(),
                    input.len(),
                    i32::from(late_error),
                )
            } != 0;
            !self.failed
        }

        pub(super) fn one(&mut self, sample: f32) -> f32 {
            let mut out = [0.];
            assert!(self.process(&[sample], &mut out, false));
            out[0]
        }
    }

    impl Drop for Owner {
        fn drop(&mut self) {
            // SAFETY: sole owner, no outstanding call. Even a cleanup report
            // consumes the allocation. Never retry or panic from Drop.
            let _ = unsafe { f02_destroy(self.ptr.as_ptr(), i32::from(self.cleanup_fault)) };
        }
    }

    pub(super) fn counts() -> [usize; 3] {
        // SAFETY: only reads thread-local instrumentation.
        unsafe { [f02_count(0), f02_count(1), f02_count(2)] }
    }

    pub(super) fn cleanup_errors() -> usize {
        // SAFETY: selector 3 reads the thread-local cleanup error counter.
        unsafe { f02_count(3) }
    }
}
use local::{Owner, cleanup_errors, counts};

fn isolated(tag: f32) -> [f32; 3] {
    let mut owner = Owner::new(0).unwrap();
    let mut out = [1.; 3];
    assert!(owner.process(&[tag, 0., 0.], &mut out, false));
    assert_eq!(out, [0., 0., tag * 0.5]);
    out
}

fn peer_trial(destroy: bool) {
    let reference_a = isolated(0.5);
    let reference_b = isolated(-0.25);
    let mut a = Owner::new(0).unwrap();
    let mut b = Owner::new(0).unwrap();
    assert_eq!(a.one(0.5), reference_a[0]);
    assert_eq!(b.one(-0.25), reference_b[0]);
    assert_eq!(a.one(0.), reference_a[1]);
    assert_eq!(b.one(0.), reference_b[1]);
    if destroy {
        drop(b);
        assert_eq!(a.one(0.), reference_a[2]);
    } else {
        assert!(b.reset(false));
        assert_eq!(a.one(0.), reference_a[2]);
        assert_eq!(b.one(0.), 0.);
        assert_eq!([b.one(-0.25), b.one(0.), b.one(0.)], reference_b);
    }
}

fn rejections() {
    let mut a = Owner::new(0).unwrap();
    let before = counts();
    for input in [
        &[][..],
        &[1.5],
        &[f32::NAN],
        &[f32::INFINITY],
        &[0.; 2],
        &[0.; 65],
    ] {
        let mut out = [1.];
        assert!(!a.process(input, &mut out, false));
        assert_eq!(out, [0.]);
    }
    assert!(!a.process(&[0.; 65], &mut [1.; 65], false));
    assert_eq!(counts(), before);
    assert!(a.process(&[0.; 64], &mut [1.; 64], false));
    let mut out = [1.; 3];
    assert!(!a.process(&[0.5, 0., 0.], &mut out, true));
    assert_eq!(out, [0.; 3]);
    let after = counts();
    assert!(!a.reset(false) && !a.process(&[0.; 3], &mut out, false));
    assert_eq!(counts(), after);
}

fn main() {
    #[cfg(deny_transfer)]
    {
        fn requires_send<T: Send>() {}
        requires_send::<Owner>();
    }
    #[cfg(deny_sharing)]
    {
        fn requires_sync<T: Sync>() {}
        requires_sync::<Owner>();
    }
    fn movable_data<T: Send + Sync>() {}
    movable_data::<[f32; 3]>();

    assert_eq!(counts(), [0, 0, 0]);
    assert!(Owner::new(1).is_none());
    assert_eq!(counts(), [0, 0, 0]);
    assert!(Owner::new(2).is_none());
    assert_eq!(counts(), [1, 1, 0]);
    let mut cancelled = Owner::new(0).unwrap();
    cancelled.cleanup_fault = true;
    drop(cancelled);
    assert_eq!(cleanup_errors(), 1);
    let mut failed_reset = Owner::new(0).unwrap();
    assert!(!failed_reset.reset(true));
    let mut out = [1.0];
    assert!(!failed_reset.process(&[0.5], &mut out, false));
    assert_eq!(out, [0.0]);
    assert!(!failed_reset.reset(false));
    drop(failed_reset);
    assert_eq!(counts(), [3, 3, 0]);
    peer_trial(false);
    peer_trial(true);
    rejections();

    // Deliberately multiplex two streams through one valid owner.
    // No second raw owner or aliasing violation is needed for the control.
    let mut shared = Owner::new(0).unwrap();
    assert_eq!(shared.one(0.5), 0.);
    assert_eq!(shared.one(-0.25), 0.);
    assert_ne!(shared.one(0.), 0.); // A's second call should still be silent.
    drop(shared);
    let [created, destroyed, calls] = counts();
    assert_eq!((created, destroyed), (13, 13));
    println!("F02 passed with {created} initializations, {destroyed} drops and {calls} calls");
    #[cfg(f05_restart)]
    restart::run();
}

#[cfg(f05_restart)]
mod restart;
