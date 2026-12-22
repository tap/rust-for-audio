// ANCHOR: units
fn main() {
    let dry = 0.25_f32;
    let wet = dry * 0.25;
    let frames = 1_usize;
    println!("frames {frames} counts {} {}", dry * 32768.0, wet * 32768.0);

    let count = 32_767_i32;
    let fits = i16::try_from(count).is_ok();
    println!("fits {fits} cast {}", count as i16);

    let note = 69.0_f64;
    let hz = 440.0 * 2.0_f64.powf((note - 69.0) / 12.0);
    println!("Hz {hz:.3}");
}
// ANCHOR_END: units
