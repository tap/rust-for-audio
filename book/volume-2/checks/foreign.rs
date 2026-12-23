// ANCHOR: forbidden
use relay::host::Guard;
fn require_send<T: Send>() {}
fn main() {
    require_send::<Guard<'static>>();
}
// ANCHOR_END: forbidden
