// ANCHOR: half_level
fn attenuate(samples: &mut [f32]) {
    for sample in samples {
        *sample *= 0.5;
    }
}

fn main() {
    let mut block = [0.0, 0.5, 1.0, 0.5, 0.0, -0.5, -1.0, -0.5, 0.0];
    println!("{block:?}");
    attenuate(&mut block);
    println!("{block:?}");
}
// ANCHOR_END: half_level

#[cfg(test)]
mod tests {
    use super::attenuate;

    #[test]
    fn preserves_sign_and_halves_peak() {
        let mut input = [-1.0, -0.25, 0.0, 0.25, 1.0];
        attenuate(&mut input);
        assert_eq!(input, [-0.5, -0.125, 0.0, 0.125, 0.5]);
    }
}
