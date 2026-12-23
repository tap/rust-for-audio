// ANCHOR: output
use crate::score::{FRAMES, RATE};
use std::fs::File;
use std::io::{self, BufWriter, Write};

fn quantize(sample: f32) -> i16 {
    assert!(sample.is_finite() && sample.abs() <= 0.5);
    (sample * 32768.0).round() as i16
}

pub fn save(path: &str, audio: &[f32]) -> io::Result<()> {
    assert_eq!(audio.len(), FRAMES);
    let pcm: Vec<i16> = audio.iter().copied().map(quantize).collect();
    let mut writer = BufWriter::new(File::create_new(path)?);
    let bytes = (2 * FRAMES) as u32;
    writer.write_all(b"RIFF")?;
    writer.write_all(&(36 + bytes).to_le_bytes())?;
    writer.write_all(b"WAVEfmt ")?;
    writer.write_all(&16_u32.to_le_bytes())?;
    writer.write_all(&1_u16.to_le_bytes())?;
    writer.write_all(&1_u16.to_le_bytes())?;
    writer.write_all(&(RATE as u32).to_le_bytes())?;
    writer.write_all(&(2 * RATE as u32).to_le_bytes())?;
    writer.write_all(&2_u16.to_le_bytes())?;
    writer.write_all(&16_u16.to_le_bytes())?;
    writer.write_all(b"data")?;
    writer.write_all(&bytes.to_le_bytes())?;
    for count in pcm {
        writer.write_all(&count.to_le_bytes())?;
    }
    writer.flush()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn silent_pcm_can_hide_pole_state() {
        let mut pole = tone_dsp::Pole::default();
        let mut tail = pole.tick(0.5);
        assert_eq!(tail, 0.125);
        for _ in 0..28_800 {
            tail = pole.tick(0.0);
        }
        assert_eq!(quantize(tail), 0);
        assert_eq!(tail.to_bits(), 2);
        assert_eq!(pole.tick(0.0).to_bits(), 2);
    }

    #[test]
    fn half_counts_round_away_from_zero() {
        assert_eq!(quantize(0.5 / 32768.0), 1);
        assert_eq!(quantize(-0.5 / 32768.0), -1);
    }

    #[test]
    #[should_panic]
    fn reject_nonfinite() {
        quantize(f32::NAN);
    }

    #[test]
    #[should_panic]
    fn reject_excess_level() {
        quantize(0.501);
    }
}
// ANCHOR_END: output
