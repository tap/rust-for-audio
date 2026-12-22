// ANCHOR: pcm
use std::fs::File;
use std::io::{self, ErrorKind, Read, Write};

fn header(bytes: u32) -> Vec<u8> {
    let mut data = b"RIFF".to_vec();
    data.extend_from_slice(&(36 + bytes).to_le_bytes());
    data.extend_from_slice(b"WAVEfmt ");
    for field in [16_u32, 0x00010001, 48000, 96000, 0x00100002] {
        data.extend_from_slice(&field.to_le_bytes());
    }
    data.extend_from_slice(b"data");
    data.extend_from_slice(&bytes.to_le_bytes());
    data
}

fn next(file: &mut File, left: &mut u32) -> io::Result<Option<i16>> {
    if *left == 0 {
        return Ok(None);
    }
    let mut pair = [0; 2];
    file.read_exact(&mut pair)?;
    *left -= 1;
    Ok(Some(i16::from_le_bytes(pair)))
}

pub fn read(path: &str) -> io::Result<Vec<i16>> {
    let mut file = File::open(path)?;
    let mut data = [0; 44];
    file.read_exact(&mut data)?;
    let bytes = u32::from_le_bytes([data[40], data[41], data[42], data[43]]);
    if !(2..=96_000).contains(&bytes) || !bytes.is_multiple_of(2) || data[..] != header(bytes) {
        return Err(ErrorKind::InvalidData.into());
    }
    let mut left = bytes / 2;
    let mut samples = Vec::new();
    while let Some(sample) = next(&mut file, &mut left)? {
        samples.push(sample);
    }
    if file.read(&mut [0])? != 0 {
        return Err(ErrorKind::InvalidData.into());
    }
    Ok(samples)
}

pub fn save(path: &str, samples: &[i16]) -> io::Result<()> {
    if !(1..=48_000).contains(&samples.len()) {
        return Err(ErrorKind::InvalidInput.into());
    }
    let mut file = File::create_new(path)?;
    file.write_all(&header(2 * samples.len() as u32))?;
    for sample in samples {
        file.write_all(&sample.to_le_bytes())?;
    }
    file.flush()
}
// ANCHOR_END: pcm
