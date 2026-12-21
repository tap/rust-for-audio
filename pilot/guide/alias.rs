fn main() {
    let mut a = vec![0.5_f32];
    let view = &a;
    let edit = &mut a;
    (*edit)[0] *= 0.5;
    println!("{view:?}");
}
