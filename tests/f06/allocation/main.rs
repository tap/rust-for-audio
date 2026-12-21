#![deny(unsafe_code)]

use std::{hint::black_box, process::ExitCode};

// The script appends the offline driver in this module to reach the private
// callback. The original timing entry point and its helpers stay unused.
#[expect(dead_code, reason = "separate entry point for allocation checks")]
mod budget;

#[allow(unsafe_code, reason = "test-only System forwarding boundary")]
mod counter {
    use std::{
        alloc::{GlobalAlloc, Layout, System},
        sync::atomic::{AtomicUsize, Ordering::SeqCst},
    };

    #[derive(Debug, Default, PartialEq)]
    pub(super) struct Counts {
        pub alloc: usize,
        pub zeroed: usize,
        pub realloc: usize,
        pub free: usize,
    }

    static ALLOC: AtomicUsize = AtomicUsize::new(0);
    static ZEROED: AtomicUsize = AtomicUsize::new(0);
    static REALLOC: AtomicUsize = AtomicUsize::new(0);
    static FREE: AtomicUsize = AtomicUsize::new(0);

    #[global_allocator]
    static HEAP: Counted = Counted;

    struct Counted;

    // SAFETY: one System backend for every operation, no metadata attached.
    // Counting uses only static integer atomics. No recursive allocation,
    // formatting, locks, TLS, checked arithmetic or unwind in the hook.
    unsafe impl GlobalAlloc for Counted {
        unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
            ALLOC.fetch_add(1, SeqCst);
            // SAFETY: forward the caller's valid nonzero layout unchanged.
            unsafe { System.alloc(layout) }
        }

        unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
            ZEROED.fetch_add(1, SeqCst);
            // SAFETY: same layout requirement, preserve zero initialization.
            unsafe { System.alloc_zeroed(layout) }
        }

        unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, size: usize) -> *mut u8 {
            REALLOC.fetch_add(1, SeqCst);
            // SAFETY: caller supplies a live System block, matching layout
            // and valid nonzero new size. Forward ownership and result as is.
            unsafe { System.realloc(ptr, layout, size) }
        }

        unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
            FREE.fetch_add(1, SeqCst);
            // SAFETY: caller transfers the live System block exactly once
            // with its matching layout. No subsequent access here.
            unsafe { System.dealloc(ptr, layout) }
        }
    }

    fn take() -> Counts {
        Counts {
            alloc: ALLOC.swap(0, SeqCst),
            zeroed: ZEROED.swap(0, SeqCst),
            realloc: REALLOC.swap(0, SeqCst),
            free: FREE.swap(0, SeqCst),
        }
    }

    // Process-wide. Only for this single-thread binary, never libtest.
    pub(super) fn observe<T>(work: impl FnOnce() -> T) -> (T, Counts) {
        take();
        let result = work();
        (result, take())
    }
}

use counter::{Counts, observe};

fn controls() {
    let (value, alloc) = observe(|| black_box(Box::new(17_u64)));
    let (_, free) = observe(|| drop(black_box(value)));
    let (mut bytes, zeroed) = observe(|| black_box(vec![0_u8; 128]));
    let (_, realloc) = observe(|| black_box(&mut bytes).reserve_exact(1));
    drop(bytes);
    for (counts, expected) in [
        (alloc, [1, 0, 0, 0]),
        (free, [0, 0, 0, 1]),
        (zeroed, [0, 1, 0, 0]),
        (realloc, [0, 0, 1, 0]),
    ] {
        println!("control {counts:?}");
        assert_eq!(
            [counts.alloc, counts.zeroed, counts.realloc, counts.free],
            expected
        );
    }
    assert_eq!(observe(|| ()).1, Counts::default());
}

fn main() -> ExitCode {
    controls();
    budget::probe()
}
