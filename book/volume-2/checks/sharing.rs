// ANCHOR: sharing
fn require_sync<T: Sync>() {}
fn main() {
    require_sync::<std::cell::Cell<u32>>();
}
// ANCHOR_END: sharing
