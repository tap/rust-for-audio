fn main() {
    let mut a = vec![0.5_f32, -0.25];
    let first = a[0];
    let b = a;
    a = vec![0.125];
    println!("{first} {first} {b:?} {a:?}");
    let view = &a;
    println!("{view:?}");
    let edit = &mut a;
    (*edit)[0] *= 0.5;
    println!("{a:?}");
}
