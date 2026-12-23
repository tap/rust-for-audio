// ANCHOR: incompatible
use relay::{Duplicate, join};
fn main() {
    let _ = join(&mut Duplicate, &mut Duplicate, 0.5);
}
// ANCHOR_END: incompatible
