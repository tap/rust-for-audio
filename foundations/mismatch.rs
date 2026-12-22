// ANCHOR: port
trait Port {
    type Input;
    type Output;
    fn tick(&mut self, x: Self::Input) -> Self::Output;
}

struct Level;

impl Port for Level {
    type Input = f32;
    type Output = f32;

    fn tick(&mut self, x: f32) -> f32 {
        x.abs()
    }
}

struct Over(f32);

impl Port for Over {
    type Input = f32;
    type Output = bool;

    fn tick(&mut self, x: f32) -> bool {
        x >= self.0
    }
}

fn route<I, P>(source: I, port: &mut P) -> Vec<P::Output>
where
    I: IntoIterator<Item = P::Input>,
    P: Port,
{
    source.into_iter().map(|x| port.tick(x)).collect()
}

fn main() {
    let audio = vec![-0.5_f32, 0.25, 0.125];
    let levels = route(audio.iter(), &mut Level);
    println!("levels {levels:?}");
    let flags = route(levels, &mut Over(0.25));
    println!("over {flags:?}");
}
// ANCHOR_END: port
