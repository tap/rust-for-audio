#![forbid(unsafe_code)]
use scoreboard::{
    language::Checked,
    machine::{Machine, Plan},
};

// ANCHOR: cli
fn main() {
    let args: Vec<_> = std::env::args_os().skip(1).take(2).collect();
    let Some(text) = args
        .first()
        .filter(|_| args.len() == 1)
        .and_then(|s| s.to_str())
    else {
        eprintln!("Pass one grouped mono expression.");
        std::process::exit(2);
    };
    match Checked::read(text) {
        Ok(tree) => {
            let plan = Plan::lower(&tree);
            let mut dsp = Machine::start(plan);
            println!("{:?}", dsp.render(&[0.5, -0.25, 0.0, 0.0]));
        }
        Err(reason) => {
            eprintln!("byte {}: {}", reason.0, reason.1);
            std::process::exit(2);
        }
    }
}
// ANCHOR_END: cli
