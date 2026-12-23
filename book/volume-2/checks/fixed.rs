#![no_std]
#![no_main]
// ANCHOR: fixed
#[cfg(planted)]
extern crate std;

use relay::{Chain, Delay, Gain, Stage};
#[panic_handler]
fn failed(_info: &core::panic::PanicInfo) -> ! {
    loop {
        core::hint::spin_loop();
    }
}

// SAFETY: sole entry in an isolated link-only image, no CRT or other _start.
// Inspection artifact only. No claim about startup stack or hardware setup.
#[unsafe(no_mangle)]
pub extern "C" fn _start() -> ! {
    let mut chain = Chain(Gain(0.5), Delay::<2>::default());
    let input = core::hint::black_box([0.5, 0.0, 0.0]);
    core::hint::black_box(input.map(|s| chain.tick(s)));
    loop {
        core::hint::spin_loop();
    }
}
// ANCHOR_END: fixed
