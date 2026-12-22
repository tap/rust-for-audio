// ANCHOR: recover
mod pcm;
use std::io;

fn recover(path: &str, samples: &[i16]) -> io::Result<bool> {
    pcm::save(path, samples)?;
    Ok(true)
}

fn run() -> io::Result<()> {
    let path = "out/gate.wav";
    let samples = pcm::read(path)?;
    let mut peak = 0;
    for sample in &samples {
        peak = peak.max(sample.unsigned_abs());
    }
    println!("frames {} peak {peak}", samples.len());
    match recover(path, &samples) {
        Ok(saved) => println!("saved {saved}"),
        Err(error) => println!("write {:?}", error.kind()),
    }
    Ok(())
}

fn main() {
    if let Err(error) = run() {
        println!("read {:?}", error.kind());
    }
}
// ANCHOR_END: recover
