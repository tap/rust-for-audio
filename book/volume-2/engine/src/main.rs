#![forbid(unsafe_code)]
use relay::plan::{Plan, SCORE, witness};
use relay::{Chain, Delay, Gain, Stage};
use std::fs::File;
use std::io::{Read, Write};

// ANCHOR: bounce
const FRAMES: u32 = 950400;
fn header(n: u32) -> [u8; 44] {
    let mut bytes =
        *b"RIFF....WAVEfmt \x10\0\0\0\x01\0\x01\0\x80\xbb\0\0\x00\x77\x01\0\x02\0\x10\0data....";
    bytes[4..8].copy_from_slice(&(36 + 2 * n).to_le_bytes());
    bytes[40..44].copy_from_slice(&(2 * n).to_le_bytes());
    bytes
}
fn bounce(src: &str, dst: &str) -> Result<(), Box<dyn std::error::Error>> {
    let mut input = Vec::new();
    File::open(src)?
        .take(45 + 2 * u64::from(FRAMES))
        .read_to_end(&mut input)?;
    if input.len() != 44 + 2 * FRAMES as usize || !input.starts_with(&header(FRAMES)) {
        return Err("expected a canonical 19.8-second mono PCM16 file at 48 kHz".into());
    }
    let mut a = Chain(Gain(0.5), Delay::<2>::default());
    let mut b = Plan::prepare(&SCORE).ok_or("invalid plan")?;
    let mut bytes = header(FRAMES + 2).to_vec();
    let samples = input[44..]
        .chunks_exact(2)
        .map(|p| f32::from(i16::from_le_bytes([p[0], p[1]])) / 32768.0);
    for x in samples.chain([0.0; 2]) {
        let y = b.tick(x);
        if a.tick(x).to_bits() != y.to_bits() {
            return Err("model mismatch".into());
        }
        bytes.extend_from_slice(&((y * 32768.0).round() as i16).to_le_bytes());
    }
    File::create_new(dst)?.write_all(&bytes)?;
    Ok(())
}
// ANCHOR_END: bounce
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<_> = std::env::args().skip(1).collect();
    match args.as_slice() {
        [flag] if flag == "--witness" => println!("{:?}", witness()),
        [src, dst] => bounce(src, dst)?,
        _ => return Err("use --witness or INPUT.wav OUTPUT.wav".into()),
    }
    Ok(())
}
