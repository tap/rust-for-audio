fn silence_first(samples: &mut Vec<f32>) {
    if samples.len() > 0 {
        samples[0] = 0.0;
    }
}

fn main() {
    let mut a = vec![0.5_f32, -0.25];
    silence_first(&mut a);
    println!("{a:?}");
}
