// ANCHOR: harbor
mod output;
mod score;
use tone_dsp::{Delay, Pole};

fn mix(dry: f32, echo: f32) -> f32 {
    dry + 0.375 * echo
}

fn process(audio: &mut [f32]) {
    let mut filter = Pole::default();
    let mut line = Delay::<{ score::ECHO }>::new();
    for sample in audio {
        let dry = filter.tick(*sample);
        let echo = line.tick(dry);
        *sample = mix(dry, echo);
    }
}

fn main() -> std::io::Result<()> {
    let mut audio = score::arrange();
    process(&mut audio);
    output::save("out/harbor.wav", &audio)?;
    println!("{} mono frames at {} Hz", audio.len(), score::RATE);
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn echo_arrives_once() {
        let mut audio = vec![0.0; score::ECHO * 2 + 1];
        audio[0] = 0.5;
        process(&mut audio);
        assert_eq!(audio[0], 0.125);
        assert_eq!(audio[1], 0.09375);
        assert!(audio[score::ECHO - 1].abs() < 1e-8);
        assert_eq!(audio[score::ECHO], 0.046875);
        assert_eq!(audio[score::ECHO + 1], 0.03515625);
        assert!(audio[score::ECHO * 2].abs() < 1e-8);
    }

    #[test]
    fn carry_state_over_bar_lines() {
        let bar = 115200;
        let mut audio = vec![0.0; bar + score::ECHO];
        audio[bar - 1] = -0.25;
        process(&mut audio);
        assert_eq!(audio[bar], -0.046875);
        assert_eq!(audio[bar - 1 + score::ECHO], -0.0234375);
    }
}
// ANCHOR_END: harbor
