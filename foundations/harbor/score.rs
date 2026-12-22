// ANCHOR: score
// Glass Harbor. All times are in mono frames at 48 kHz.
pub const RATE: usize = 48_000;
const BEAT: usize = RATE * 60 / 100;
const BAR: usize = 4 * BEAT;
pub const ECHO: usize = 3 * BEAT / 4;
pub const FRAMES: usize = 8 * BAR + BEAT;

// Bass, three sustained notes, then a five-note phrase. MIDI keys only.
const BARS: [[u8; 9]; 8] = [
    [38, 57, 61, 66, 69, 76, 73, 69, 66],
    [37, 57, 64, 69, 71, 73, 76, 73, 69],
    [47, 57, 62, 66, 66, 73, 74, 78, 76],
    [43, 55, 59, 66, 74, 71, 69, 66, 62],
    [40, 55, 59, 62, 67, 71, 74, 76, 78],
    [42, 57, 61, 64, 73, 69, 76, 73, 69],
    [43, 59, 62, 66, 71, 74, 78, 81, 76],
    [38, 57, 59, 66, 69, 76, 73, 69, 74],
];

struct Note {
    start: usize,
    length: usize,
    key: u8,
    level: f32,
    attack: usize,
    release: usize,
}

fn frequency(key: u8) -> u64 {
    // C4 through B4 rounded to millihertz, then scaled by octaves.
    const MHZ: [u64; 12] = [
        261626, 277183, 293665, 311127, 329628, 349228, 369994, 391995, 415305, 440000, 466164,
        493883,
    ];
    let base = MHZ[usize::from(key % 12)];
    match key / 12 {
        3 => base / 4,
        4 => base / 2,
        5 => base,
        6 => base * 2,
        _ => panic!("key outside the fixed score"),
    }
}

fn voice(phase: f32) -> f32 {
    let triangle = 1.0 - 4.0 * ((phase + 0.25).fract() - 0.5).abs();
    triangle * (2.0 - triangle.abs())
}

impl Note {
    fn add(&self, bus: &mut [f32]) {
        let step = frequency(self.key);
        let scale = RATE as u64 * 1000;
        let span = &mut bus[self.start..self.start + self.length];
        for (i, sample) in span.iter_mut().enumerate() {
            let rise = i as f32 / self.attack as f32;
            let fall = (self.length - 1 - i) as f32 / self.release as f32;
            let envelope = rise.min(fall).min(1.0);
            let phase = (i as u64 * step % scale) as f32 / scale as f32;
            let tone = 0.875 * voice(phase) + 0.125 * voice(2.0 * phase);
            *sample += self.level * envelope * tone;
        }
    }
}

pub fn arrange() -> Vec<f32> {
    let mut bus = vec![0.0; FRAMES];
    for (bar, keys) in BARS.iter().enumerate() {
        let start = bar * BAR;
        for (part, &key) in keys[..4].iter().enumerate() {
            Note {
                start,
                length: BAR,
                key,
                level: if part == 0 { 0.1 } else { 0.045 },
                attack: if part == 0 { 960 } else { 5760 },
                release: 9600,
            }
            .add(&mut bus);
        }
        let rhythm = if bar % 2 == 0 {
            [0, 2, 5, 8, 11, 16]
        } else {
            [0, 3, 6, 8, 10, 16]
        };
        for (i, &key) in keys[4..].iter().enumerate() {
            let length = (rhythm[i + 1] - rhythm[i]) * (BEAT / 4);
            Note {
                start: start + rhythm[i] * (BEAT / 4),
                length,
                key,
                level: [0.112, 0.068, 0.092, 0.075, 0.1][i],
                attack: 240,
                release: length - 480,
            }
            .add(&mut bus);
        }
    }
    bus
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn clock_and_tuning() {
        assert_eq!((BEAT, ECHO, FRAMES), (28800, 21600, 950400));
        assert_eq!(frequency(69), 440000);
        assert_eq!(voice(0.25), 1.0);
        assert_eq!(voice(0.75), -1.0);
    }

    #[test]
    fn events_release_before_the_flush() {
        let audio = arrange();
        for bar in audio[..8 * BAR].chunks_exact(BAR) {
            assert_eq!((bar[0], bar[BAR - 1]), (0.0, 0.0));
            assert!(bar.iter().any(|x| x.abs() > 0.1));
        }
        assert!(audio[8 * BAR..].iter().all(|&x| x == 0.0));
    }
}
// ANCHOR_END: score
