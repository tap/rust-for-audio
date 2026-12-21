pub fn gain(mut samples: Vec<f32>, factor: f32) {
    for i in 0..samples.len() {
        samples[i] *= factor;
    }
}
