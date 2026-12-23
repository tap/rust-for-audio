#![forbid(unsafe_code)]
use scoreboard::language::Checked;
use scoreboard::machine::{Machine, Plan, reference};
use std::io::{Read, Write, stdin, stdout};

const FRAMES: usize = 950_400;

// ANCHOR: take
fn main() -> Result<(), &'static str> {
    let text = std::env::args().nth(1).ok_or("missing expression")?;
    let tree = Checked::read(&text).map_err(|_| "unsupported score")?;
    let plan = Plan::lower(&tree);
    let mut bytes = Vec::new();
    stdin()
        .take(2 * FRAMES as u64 + 1)
        .read_to_end(&mut bytes)
        .map_err(|_| "read")?;
    if bytes.len() != 2 * FRAMES {
        return Err("wrong input length");
    }
    let mut input: Vec<f32> = bytes
        .chunks_exact(2)
        .map(|b| f32::from(i16::from_le_bytes([b[0], b[1]])) / 32768.0)
        .collect();
    input.resize(FRAMES + plan.latency(), 0.0);
    let expected = reference(&tree, &input);
    let mut player = Machine::start(plan);
    let mut result = Vec::with_capacity(4 * input.len());
    // An odd block size puts event and block boundaries out of step.
    for (i, block) in input.chunks(127).enumerate() {
        for (j, y) in player.render(block).into_iter().enumerate() {
            if y.to_bits() != expected[127 * i + j].to_bits() {
                return Err("chunked plan differs from whole-buffer reference");
            }
            result.extend_from_slice(&y.to_le_bytes());
        }
    }
    stdout().lock().write_all(&result).map_err(|_| "write")
}
// ANCHOR_END: take
