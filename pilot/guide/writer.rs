// Supplied I.07 offline helper. Revisit failures at I.15. Never use on a callback.
use std::io::Write;
pub struct Writer {
    file: std::fs::File,
    left: u32,
}

pub fn open(path: &str, frames: u32) -> Writer {
    assert!((1..=48000).contains(&frames));
    let mut file = std::fs::File::create_new(path).expect("create fresh output file");
    let bytes = frames * 2;
    file.write_all(b"RIFF").unwrap();
    file.write_all(&(36 + bytes).to_le_bytes()).unwrap();
    file.write_all(b"WAVEfmt ").unwrap();
    for field in [16_u32, 0x00010001, 48000, 96000, 0x00100002] {
        file.write_all(&field.to_le_bytes()).unwrap();
    }
    file.write_all(b"data").unwrap();
    file.write_all(&bytes.to_le_bytes()).unwrap();
    Writer { file, left: frames }
}

impl Writer {
    pub fn sample(&mut self, x: f32) {
        assert!(self.left > 0 && x.is_finite() && x.abs() <= 0.5);
        let pcm = (x * 32768.).round() as i16;
        self.file.write_all(&pcm.to_le_bytes()).unwrap();
        self.left -= 1;
    }
    pub fn finish(mut self) {
        assert_eq!(self.left, 0);
        self.file.flush().unwrap();
    }
}
